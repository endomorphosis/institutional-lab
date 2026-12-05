"""Do not construct a frozen panel world: use hand-built journals and test doubles."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from validation.regime_destination_admission_prospective import execute, protocol, score
from validation.regime_capacity_exit_prospective import execute as codec


ROSTER = [[pid, pid // 10] for pid in range(30)]
HOME = "0" * 10 + "1" * 10 + "2" * 10
RUNNER = "a" * 64
SCORER = "b" * 64


def arm_stub(design, key):
    _, _, placement, vector, gate = key
    ticks = [["1" * 30, "1" * 30, HOME, [], 0] for _ in range(8)]
    if (gate and placement == tuple(design["roles"]) and vector == (36, 30, 30)):
        ticks[0][2:] = ["2" + HOME[1:], [
            [score.POLICY, 0, 1, [0], [30, 1, 36, 30]],
            [score.COMMIT, 0, 2, [0], 2],
        ], 2]
        for tick in ticks[1:]:
            tick[2] = "2" + HOME[1:]
    return "c" * 64, ROSTER, {
        "placement": list(placement), "destination_admission_ceilings": list(vector),
        "exit_enabled": gate, "ticks": ticks,
        "native_trace_sha256": codec._digest(ticks), "closing_rng_sha256": "d" * 64,
    }


class DestinationAdmissionHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design = protocol.load_design()
        cls.trace = execute._collect(cls.design, RUNNER, SCORER, arm_stub)

    def test_complete_panel_exact_nonzero_contrast(self):
        report = score.score_trace(codec._gzip(codec._compact(self.trace)), RUNNER, SCORER)
        self.assertEqual(report["validated_cells"], 384)
        self.assertEqual(report["negative_control"]["exit_off_uniform_to_rotation_pairs"], 144)
        for scope, n in [(report["pooled"], 480),
                         *((x, 240) for x in report["by_ecology"].values()),
                         *((x, 60) for x in report["by_ecology_seed_block"])]:
            self.assertEqual(scope["opening_founders_per_regime_per_vector_exit_arm"], n)
            for result in scope["per_comparator"].values():
                observed = result[score.PRIMARY]["mean_rotations_minus_uniform"]
                self.assertEqual(observed, score.base._signed(Fraction(1, 180)))
            moved = scope["absolute_arms"][3]
            self.assertEqual(moved["founder_totals_by_opening_regime"]["neo_monarchy"][score.PRIMARY], n // 60)
            self.assertEqual(moved["native_world_movement_totals"][score.MOVEMENT[-1]], n // 60)

    def test_bad_archives_fail_closed(self):
        for mutate in [
            lambda t: t.update(scorer_sha256="e" * 64),
            lambda t: t["blocks"][0]["arms"].pop(),
            lambda t: t["blocks"][0]["arms"][2].update(closing_rng_sha256="e" * 64),
        ]:
            trace = deepcopy(self.trace)
            mutate(trace)
            with self.assertRaises(ValueError):
                score.score_trace(codec._compact(trace), RUNNER, SCORER)

    def test_route_returns_and_death_are_not_alive_away(self):
        key = next(k for k in protocol.world_keys(self.design) if k[3:] == ((36, 30, 30), True))
        _, _, arm = arm_stub(self.design, key)
        ticks = arm["ticks"]
        ticks[0][2] = "22" + HOME[2:]
        ticks[0][3] = [
            [score.POLICY, 0, 1, [1, 0], [30, 2, 36, 30]],   # Wrong household order.
            [score.POLICY, 0, 2, [0, 1], [30, 2, 36, 30]],   # Same destination.
            [score.COMMIT, 0, 2, [0, 1], 2],
        ]
        ticks[1][2:] = ["02" + HOME[2:], [[score.COMMIT, 2, 0, [0], 1]], 1]
        for i, tick in enumerate(ticks[2:]):
            tick[:3] = ["1" * 30 if not i else "1-".ljust(30, "1"),
                        "10".ljust(30, "1"), "0-" + HOME[2:]]
        arm["native_trace_sha256"] = codec._digest(ticks)
        validate = lambda: score.validate_arm(arm, dict(ROSTER), self.design, (list(key[2]), list(key[3]), True))
        counts, moves = validate()
        self.assertEqual([counts[0][m] for m in
                          (score.PRIMARY, "distinct_founder_movers", "moved_alive_home", "moved_dead")],
                         [0, 2, 1, 1])
        self.assertEqual(moves[score.MOVEMENT[-1]], 0)
        for row, idx, invalid in [(0, 2, "12" + HOME[2:]), (2, 2, "02" + HOME[2:]),
                                  (1, 4, 2), (3, 0, "1" * 30)]:
            previous = ticks[row][idx]
            ticks[row][idx] = invalid
            arm["native_trace_sha256"] = codec._digest(ticks)
            with self.assertRaises(ValueError):
                validate()
            ticks[row][idx] = previous
        for event, column, invalid in [(ticks[0][3][2], 1, 1), (ticks[0][3][1][4], 3, 36)]:
            previous = event[column]
            event[column] = invalid
            arm["native_trace_sha256"] = codec._digest(ticks)
            with self.assertRaises(ValueError):
                validate()
            event[column] = previous

    def test_denial_after_nonfounder_commit_rejected(self):
        key = next(k for k in protocol.world_keys(self.design) if k[3:] == ((32, 32, 32), True))
        _, _, arm = arm_stub(self.design, key)
        arm["ticks"][0][3:] = [[
            [score.COMMIT, 0, 2, [100], 1],
            [score.POLICY, 2, 1, [100], [32, 1, 36, 32]],
        ], 1]
        arm["native_trace_sha256"] = codec._digest(arm["ticks"])
        with self.assertRaisesRegex(ValueError, "after a household member committed"):
            score.validate_arm(arm, dict(ROSTER), self.design, (list(key[2]), list(key[3]), True))

    def test_projection_reads_actual_living_site_not_journal(self):
        class FakeWorld:
            def __init__(self):
                self.tick = 0
                self.observations, self.mechanism_events, self.outflows = [], [], {}
                self.people = [SimpleNamespace(pid=8, group=0), SimpleNamespace(pid=9, group=1)]
            def living(self):
                return self.people
            def step(self):
                self.tick = 1
                self.people = [SimpleNamespace(pid=8, group=2)]
                self.observations = [dict(pid=i, tick=1, scope="final_after_migration", consumption=0)
                                     for i in (8, 9)]
            def check(self):
                pass
        self.assertEqual(execute._tick_projection(FakeWorld(), 1, [(8, 0), (9, 1), (10, 2)]),
                         ["00-", "100", "2--", [], 0])

    def test_mocked_one_shot_holds_lock_and_never_overwrites(self):
        with TemporaryDirectory() as root:
            folder = Path(root)
            target = folder / execute.TARGET.name
            runner = sha256(Path(execute.__file__).read_bytes()).hexdigest()
            scorer = sha256(Path(score.__file__).read_bytes()).hexdigest()
            with patch.multiple(execute, HERE=folder, TARGET=target, _arm=arm_stub):
                with self.assertRaises(ValueError):
                    execute.run_once(RUNNER, scorer)
                self.assertFalse((folder / "execution.runlock").exists())
                execute.run_once(runner, scorer)
                archive = target.read_bytes()
                self.assertEqual(score.score_trace(archive, runner, scorer)["validated_cells"], 384)
                with self.assertRaises(FileExistsError):
                    execute.run_once(runner, scorer)
                self.assertEqual(target.read_bytes(), archive)
                target.unlink()
                with self.assertRaises(FileExistsError):
                    execute.run_once(runner, scorer)
                self.assertTrue((folder / "execution.runlock").exists())
