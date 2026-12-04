"""Strict engine-free score tests; all test input traces are fabricated."""

from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_admission_exit_prospective import protocol, score

RUNNER = "a" * 64
COMMAND = [sys.executable, "-m", "validation.regime_admission_exit_prospective.score"]


def fixture():
    design = protocol.load_design()
    blocks = []
    founders = [[i, i // 10] for i in range(30)]
    for env, seed in product(design["environments"], design["seeds"]):
        arms = []
        for place, cap, gate in product(design["placements"], (32, 36), (False, True)):
            alive = "0" + "1" * 29
            # Opening founder 0 dies during tick one, with a recorded zero; later rows omit them.
            first = "0" * 30
            if cap == 36 and gate:
                doses = {"neo_monarchy": "1", "resident_vote": "2", "hereditary": "0"}
                first = "0" + doses[place[0]] * 9 + doses[place[1]] * 10 + doses[place[2]] * 10
            ticks = [[first, alive, [], 0]] + [["-" + "1" * 29, alive, [], 0] for _ in range(7)]
            if gate:
                ticks[0][2].append([score.PHYSICAL, 1, 2, [11], None])
                if cap == 32:
                    ticks[0][2].append([score.POLICY, 1, 0, [11, 42], [31, 2, 36, 32]])
                ticks[0][2].append([score.COMMIT, 0, 1, [1, 43], 2])
                ticks[0][3] = 2
                ticks[1][2].append([score.COMMIT, 1, 0, [1], 1])
                ticks[1][3] = 1
            arms.append({
                "placement": list(place), "admission_policy_ceiling": cap, "exit_enabled": gate,
                "ticks": ticks, "native_trace_sha256": score.prior._digest(ticks), "closing_rng_sha256": "b" * 64,
            })
        blocks.append({"environment": env, "seed": seed, "opening_founders": deepcopy(founders),
                       "opening_sha256": sha256(f"{env}:{seed}".encode()).hexdigest(), "arms": arms})
    return {"schema": score.TRACE, "design_sha256": protocol.DESIGN_SHA256, "runner_sha256": RUNNER,
            "blocks": blocks}


def run(trace, expected=RUNNER):
    return score.score_trace(score.prior._gzip(score.prior._compact(trace)), expected)


def _rehash(arm):
    arm["native_trace_sha256"] = score.prior._digest(arm["ticks"])


class AdmissionOnlyExitExecutionTest(unittest.TestCase):
    def test_direct_fixture_counts_and_exact_primary_arms(self):
        observed = run(fixture())
        self.assertEqual(observed["validated_cells"], 192)
        self.assertEqual(observed["negative_control"], {
            "exit_off_matched_ceiling_pairs": 48, "identical_ticks_and_closing_rng": True,
        })
        self.assertEqual(len(observed["by_ecology_seed_block"]), 8)
        for val, denom in [(observed["pooled"], 480), *[(block, 60) for block in observed["by_ecology_seed_block"]],
                           *[(eco, 240) for eco in observed["by_ecology"].values()]]:
            self.assertEqual(val["opening_founders_per_origin_per_ceiling_exit_arm"], denom)
            for comp, exact, sign in (("resident_vote", "-29/30", "negative"), ("hereditary", "29/30", "positive")):
                result = val["per_comparator"][comp]["primary_founder_meal_units"]
                self.assertEqual(result["ceiling36_minus_ceiling32"], {"exact": exact, "sign": sign})
                self.assertEqual(result["neo_minus_comparator_exit_effect_by_ceiling"]["32"],
                                 {"exact": "0", "sign": "tie"})
        for arm in observed["pooled"]["absolute_arms"]:
            gate = arm["exit_enabled"]
            cap = arm["admission_policy_ceiling"]
            self.assertEqual(arm["native_world_movement_totals"], {
                "household_commits": 96 if gate else 0, "person_crossings": 144 if gate else 0,
                "transport_food_units": 144 if gate else 0,
                "physical_capacity_rejected_requests": 48 if gate else 0,
                "policy_capacity_rejected_requests": 48 if gate and cap == 32 else 0,
            })
            for origin in arm["founder_totals_by_opening_regime"].values():
                self.assertEqual(origin["founder_survivors"], 464)
                self.assertEqual(origin["distinct_founder_movers"], 16 if gate else 0)

    def test_exit_off_tick_rng_and_journal_noop_checks(self):
        for kind in ("tick", "rng", "journal"):
            trace = fixture()
            arm = trace["blocks"][0]["arms"][2]
            if kind == "tick":
                arm["ticks"][0][0] = "1" + "0" * 29
            elif kind == "rng":
                arm["closing_rng_sha256"] = "1" * 64
            else:
                arm["ticks"][0][2].append([score.PHYSICAL, 1, 2, [11], None])
            _rehash(arm)
            with self.assertRaisesRegex(ValueError, "exit-off arms differ|exit closed"):
                run(trace)

    def test_policy_guard_rejects_inconsistent_bounds_and_wide_denial(self):
        mutations = ([30, 2, 36, 32], [35, 2, 36, 32], [31, 3, 36, 32],
                     [31, 2, 35, 32], [31, 2, 36, 31], [-1, 2, 36, 32], [31, True, 36, 32])
        for bad in mutations:
            trace = fixture()
            arm = trace["blocks"][0]["arms"][1]
            arm["ticks"][0][2][1][4] = bad
            _rehash(arm)
            with self.assertRaisesRegex(ValueError, "policy capacity rejection"):
                run(trace)
        trace = fixture()
        wide = trace["blocks"][0]["arms"][3]
        wide["ticks"][0][2].append([score.POLICY, 1, 2, [11, 42], [31, 2, 36, 32]])
        _rehash(wide)
        with self.assertRaisesRegex(ValueError, "wide-arm denial"):
            run(trace)

    def test_native_tampering_and_repeated_commit_fail(self):
        for kind, message in (("cost", "outflow delta"), ("repeated", "more than once"),
                              ("physical", "null payload"), ("lineage", "opening-alive lineage"),
                              ("dead", "native household journal"), ("digest", "digest mismatch")):
            trace = fixture()
            arm = trace["blocks"][0]["arms"][1]
            if kind in ("cost", "digest"):
                arm["ticks"][0][3] += 1
            elif kind == "repeated":
                arm["ticks"][0][2].append([score.COMMIT, 1, 0, [1], 0])
            elif kind == "physical":
                arm["ticks"][0][2][0][4] = [31, 2, 36, 32]
            elif kind == "lineage":
                arm["ticks"][1][0] = "0" + "1" * 29
            else:
                arm["ticks"][0][2][-1][3] = [0, 43]
            if kind != "digest":
                _rehash(arm)
            with self.assertRaisesRegex(ValueError, message):
                run(trace)

    def test_coverage_roster_and_expected_runner_validation(self):
        for kind, message in (("block", "missing or extra"), ("arm", "planned key"),
                              ("roster", "founder roster"), ("runner", "runner digest")):
            trace = fixture()
            if kind == "block":
                trace["blocks"].pop()
            elif kind == "arm":
                trace["blocks"][0]["arms"][1] = trace["blocks"][0]["arms"][0]
            elif kind == "roster":
                trace["blocks"][0]["opening_founders"][1] = trace["blocks"][0]["opening_founders"][0]
            else:
                trace["runner_sha256"] = "f" * 64
            with self.assertRaisesRegex(ValueError, message):
                run(trace)

    def test_gzip_cli_and_score_stay_engine_free_and_exclusive(self):
        archive = score.prior._gzip(score.prior._compact(fixture()))
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "test.json.gz"
            src.write_bytes(archive)
            cmd = COMMAND + [str(src), "--expected-runner-sha256", RUNNER]
            opts = {"cwd": score.base.ROOT, "capture_output": True}
            out = subprocess.run(cmd, check=True, **opts).stdout
            self.assertEqual(json.loads(out), score.score_trace(archive, RUNNER))
            self.assertNotEqual(subprocess.run(cmd + ["--output", str(src)], **opts).returncode, 0)
            self.assertEqual(src.read_bytes(), archive)
            code = ("import sys; from pathlib import Path;"
                    "from validation.regime_admission_exit_prospective.score import score_trace;"
                    "score_trace(Path(sys.argv[1]).read_bytes());"
                    "assert not any(n.startswith('institutional_lab') for n in sys.modules)")
            subprocess.run([sys.executable, "-c", code, str(src)], check=True, **opts)


if __name__ == "__main__":
    unittest.main()
