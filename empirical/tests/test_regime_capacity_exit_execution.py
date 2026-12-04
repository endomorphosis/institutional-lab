from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

from validation.regime_capacity_exit_prospective import execute, protocol

COMMAND = [sys.executable, "-m", "validation.regime_capacity_exit_prospective.execute"]


def arm_fixture(design, env, seed, placement, capacity, gate):
    """Fabricated native receipts; no simulator construction or call."""
    founders = [[i, i // 10] for i in range(30)]
    ticks = [["0" * 30, "0" + "1" * 29, [], 0]]
    ticks.extend([["-" + "1" * 29, "0" + "1" * 29, [], 0] for _ in range(7)])
    if gate:
        ticks[0][2].append([execute.COMMIT, 0, 1, [1, 42], 2])
        ticks[0][3] = 2
        if capacity == 32:
            ticks[0][2].append([execute.REJECT, 1, 2, [11, 43], execute.CAPACITY])
        ticks[1][2].append([execute.COMMIT, 1, 0, [1], 1])
        ticks[1][3] = 1
    return sha256(f"{env}:{seed}".encode()).hexdigest(), founders, {
        "placement": list(placement), "group_capacity": capacity, "exit_enabled": gate,
        "ticks": ticks, "native_trace_sha256": execute._digest(ticks), "closing_rng_sha256": "a" * 64,
    }


def trace_fixture():
    return execute._collect(execute._design(), arm_fixture)


class CapacityExitExecutionTest(unittest.TestCase):
    def test_mock_native_tick_preserves_zero_absence_and_event_scope(self):
        class FakeObservationWorld:
            def __init__(self):
                self.tick = 0
                self.outflows = Counter()
                self.observations = []
                self.mechanism_events = []
                self.alive = {2, 3, 42}

            def living(self):
                return [SimpleNamespace(pid=pid) for pid in sorted(self.alive)]

            def step(self):
                self.tick += 1
                self.observations.extend(dict(pid=pid, tick=self.tick, consumption=0 if pid == 2 else 2,
                                              scope="final_after_migration") for pid in sorted(self.alive))
                self.alive.remove(2)
                self.mechanism_events = [
                    dict(event=execute.REJECT, tick=1, accepted=False, reason="no_strict_advantage"),
                    dict(event=execute.REJECT, tick=1, accepted=False, reason=execute.CAPACITY,
                         origin=0, destination=1, household=[3]),
                    dict(event=execute.COMMIT, tick=1, accepted=True, origin=0, destination=2,
                         household=[3, 42], food_cost=2),
                ]
                self.outflows["migration"] = 2

            def check(self):
                pass

        class BrokenObservationWorld(FakeObservationWorld):
            def step(self):
                super().step()
                self.observations.pop()  # nonfounders also must appear in exact opening roster projection

        founders = [[2, 0], [3, 0], [4, 1]]
        result = execute._capture_tick(FakeObservationWorld(), 1, founders)
        self.assertEqual(result, ["02-", "010", [
            [execute.REJECT, 0, 1, [3], execute.CAPACITY],
            [execute.COMMIT, 0, 2, [3, 42], 2],
        ], 2])
        with self.assertRaisesRegex(ValueError, "living opening roster"):
            execute._capture_tick(BrokenObservationWorld(), 1, founders)

    def test_complete_fixture_scores_costs_distinct_founders_and_nonfounders(self):
        trace = trace_fixture()
        self.assertEqual(len(trace["blocks"]), 8)
        self.assertEqual(len(trace["blocks"][0]["arms"]), 24)
        summary = execute.score_trace(execute._gzip(execute._compact(trace)))["frozen_score"]
        self.assertEqual(summary["validated_cells"], 192)
        for row in summary["pooled"]["absolute_arms"]:
            cap, gate = row["group_capacity"], row["exit_enabled"]
            self.assertEqual(row["native_world_movement_totals"], {
                "household_commits": 96 if gate else 0, "person_crossings": 144 if gate else 0,
                "transport_food_units": 144 if gate else 0,
                "capacity_rejected_requests": 48 if gate and cap == 32 else 0,
            })
            for role, counts in row["founder_totals_by_opening_regime"].items():
                with self.subTest(cap=cap, gate=gate, role=role):
                    self.assertEqual(counts, dict(founder_survivors=464, founder_meal_units=3248,
                                                  distinct_founder_movers=16 if gate else 0))

    def test_tamper_refusal_digest_cost_resurrection_coverage(self):
        trace = trace_fixture()
        mutations = (
            (lambda r: r["blocks"].pop(), "missing or extra", False),
            (lambda r: r["blocks"][0]["arms"].append(r["blocks"][0]["arms"][0]), "block/arms", False),
            (lambda r: r["blocks"][0]["arms"][1]["ticks"][0].__setitem__(3, 3), "digest mismatch", False),
            (lambda r: r["blocks"][0]["arms"][1]["ticks"][0].__setitem__(3, 3), "outflow delta", True),
            (lambda r: r["blocks"][0]["arms"][1]["ticks"][1].__setitem__(1, "1" * 30), "lineage", True),
            (lambda r: r["blocks"][0]["arms"][1]["ticks"][7][2].append(
                [execute.REJECT, 0, 1, [1], "no_strict_advantage"]), "unexpected rejection reason", True),
        )
        for mutate, message, redigest in mutations:
            changed = deepcopy(trace)
            mutate(changed)
            if redigest:
                arm = changed["blocks"][0]["arms"][1]
                arm["native_trace_sha256"] = execute._digest(arm["ticks"])
            with self.assertRaisesRegex(ValueError, message):
                execute.score_trace(execute._compact(changed))
        changed = deepcopy(trace)
        arm = changed["blocks"][0]["arms"][0]
        arm["ticks"][0][2].append([execute.REJECT, 0, 1, [1], execute.CAPACITY])
        arm["native_trace_sha256"] = execute._digest(arm["ticks"])
        with self.assertRaisesRegex(ValueError, "exit closed"):
            execute.score_trace(execute._compact(changed))

    def test_block_divergence_stops_mocked_execution_without_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "frame.json.gz"
            lock = target.with_name(target.name + ".runlock")
            calls = []
            def divergent(*args):
                self.assertTrue(lock.is_file())
                calls.append(args)
                opening, founders, arm = arm_fixture(*args)
                if len(calls) == 2:
                    return "c" * 64, founders, arm
                return opening, founders, arm
            with self.assertRaisesRegex(ValueError, "differs within block"):
                execute.run_once(target, arm_runner=divergent)
            self.assertEqual(len(calls), 2)
            self.assertFalse(target.exists())
            self.assertTrue(lock.exists())
            with self.assertRaises(FileExistsError):
                execute.run_once(target, arm_runner=divergent)
            self.assertEqual(len(calls), 2)

    def test_mocked_run_reserves_target_then_publishes_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "frame.json.gz"
            lock = target.with_name(target.name + ".runlock")
            calls = []
            def mock(*args):
                self.assertTrue(lock.is_file())
                self.assertFalse(target.exists())
                calls.append(args[1:])
                return arm_fixture(*args)
            execute.run_once(target, arm_runner=mock)
            data = target.read_bytes()
            self.assertEqual(data, execute._gzip(execute._compact(trace_fixture())))
            self.assertEqual(len(calls), 192)
            self.assertEqual(len(set((env, seed, tuple(place), cap, gate)
                                     for env, seed, place, cap, gate in calls)), 192)
            self.assertFalse(lock.exists())
            with self.assertRaises(FileExistsError):
                execute.run_once(target, arm_runner=mock)
            self.assertEqual(target.read_bytes(), data)
            self.assertEqual(len(calls), 192)

    def test_score_cli_gzip_or_json_engine_free_and_no_overwrite(self):
        raw = execute._compact(trace_fixture())
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "fixture.json.gz"
            archive.write_bytes(execute._gzip(raw))
            plain = archive.with_suffix("")
            plain.write_bytes(raw)
            cmd = COMMAND + ["score"]
            observed = subprocess.run(cmd + [str(archive)], cwd=protocol.ROOT, check=True,
                                      capture_output=True).stdout
            seen = json.loads(observed)
            self.assertEqual(seen, execute.score_trace(archive.read_bytes()))
            self.assertEqual(seen["frozen_score"], execute.score_trace(plain.read_bytes())["frozen_score"])
            code = (
                "import sys; from pathlib import Path; "
                "from validation.regime_capacity_exit_prospective import execute; "
                "execute.score_trace(Path(sys.argv[1]).read_bytes()); "
                "assert not any(n.startswith('institutional_lab') for n in sys.modules)"
            )
            subprocess.run([sys.executable, "-c", code, str(archive)], cwd=protocol.ROOT, check=True)
            refused = subprocess.run(cmd + [str(archive), "--output", str(archive)],
                                     cwd=protocol.ROOT, capture_output=True)
            self.assertNotEqual(refused.returncode, 0)
            self.assertEqual(archive.read_bytes(), execute._gzip(raw))


if __name__ == "__main__":
    unittest.main()
