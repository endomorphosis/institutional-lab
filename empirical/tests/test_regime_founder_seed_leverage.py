from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_deprivation_prospective import seed_leverage as leverage

ROOT = Path(__file__).resolve().parents[2]
REPORT = leverage.HARM_PATH.with_name("seed_leverage_report.json")


class FounderSeedLeverageTest(unittest.TestCase):
    def test_canonical_extrema_and_sign_thresholds(self):
        result = leverage.deletion_profile({8: -1, 9: 2, 7: 2}, 10)
        self.assertEqual(result["full_panel_rate"], "1/10")
        self.assertIsNone(result["first_tie"])
        self.assertEqual(result["first_strict_opposite_sign"], {
            "deleted_seed_count": 2, "deleted_seeds": [7, 9], "rate": "-1/10",
        })
        one = result["by_deleted_seed_count"][1]
        self.assertEqual(one["canonical_minimizing_deleted_seeds"], [7])
        self.assertEqual(one["canonical_maximizing_deleted_seeds"], [8])
        self.assertEqual(one["attainable_rate_range"], ["1/20", "1/5"])

    def test_tied_full_panel_and_invalid_inputs(self):
        tied = leverage.deletion_profile({2: 1, 3: -1}, 10)
        self.assertEqual(tied["first_tie"], {"deleted_seed_count": 0, "deleted_seeds": [], "rate": "0"})
        self.assertIsNone(tied["first_strict_opposite_sign"])
        self.assertEqual(leverage.deletion_profile({1: Fraction(1, 2)}, 2)["full_panel_rate"], "1/4")
        for values, denom in (({}, 1), ({True: 0}, 1), ({1: 0.5}, 1), ({1: 0}, False)):
            with self.assertRaises(ValueError):
                leverage.deletion_profile(values, denom)

    def test_direct_trace_and_retained_subset_bitmask_oracle(self):
        trace = json.loads(leverage.harm_order.SOURCE.read_bytes())
        report = json.loads(REPORT.read_bytes())
        raw = defaultdict(Counter)
        for block in trace["blocks"]:
            seed = block["seed"]
            for arm in block["arms"]:
                orientation = 1 if arm["exit_enabled"] else -1
                for (_, site), meal, living in zip(block["founders"], arm["meals"], arm["alive"], strict=True):
                    key = seed, arm["placement"][site]
                    death = living == "0"
                    streak = "00" in meal
                    for metric, active in (("death", death), ("streak", streak),
                                           ("either", death or streak), ("both", death and streak)):
                        if active:
                            raw[key][metric] += orientation
        seeds = sorted({seed for seed, _ in raw})
        self.assertEqual(len(seeds), 8)
        for other, comparison in report["comparisons_neo_minus_other_for_exit_on_minus_off"].items():
            for metric, profile in comparison["metrics"].items():
                def local(seed, target):
                    return raw[seed, "neo_monarchy"][target] - raw[seed, other][target]
                values = defaultdict(list)
                for retained in range(1, 1 << len(seeds)):
                    kept = [s for j, s in enumerate(seeds) if retained & (1 << j)]
                    deleted = tuple(s for s in seeds if s not in kept)
                    if metric == leverage.PRIMARY:
                        value = Fraction(sum(local(s, "death") + local(s, "streak") for s in kept), 2)
                    else:
                        value = sum(local(s, metric) for s in kept)
                    values[len(deleted)].append((Fraction(value) / (120 * len(kept)), deleted))
                for row in profile["by_deleted_seed_count"]:
                    entries = values[row["deleted_seed_count"]]
                    possible = [v for v, _ in entries]
                    self.assertEqual(row["sign_counts"], dict(
                        negative=sum(x < 0 for x in possible),
                        tie=sum(x == 0 for x in possible),
                        positive=sum(x > 0 for x in possible),
                    ))
                    self.assertEqual(list(map(Fraction, row["attainable_rate_range"])),
                                     [min(possible), max(possible)])
                    for kind, bound in (("min", min(possible)), ("max", max(possible))):
                        key = "canonical_" + kind + "imizing_deleted_seeds"
                        self.assertEqual(tuple(row[key]), min(ids for v, ids in entries if v == bound))

    def test_retained_primary_landmarks(self):
        values = json.loads(REPORT.read_bytes())["comparisons_neo_minus_other_for_exit_on_minus_off"]
        vote = values["resident_vote"]["metrics"][leverage.PRIMARY]
        heir = values["hereditary"]["metrics"][leverage.PRIMARY]
        self.assertEqual((vote["full_panel_rate"], heir["full_panel_rate"]), ("-1/24", "1/384"))
        self.assertEqual(vote["first_strict_opposite_sign"]["deleted_seed_count"], 4)
        self.assertIsNone(vote["first_tie"])
        self.assertEqual(vote["by_deleted_seed_count"][4]["sign_counts"], {"negative": 68, "tie": 0, "positive": 2})
        self.assertEqual(heir["first_strict_opposite_sign"]["deleted_seed_count"], 1)
        self.assertEqual(heir["first_tie"]["deleted_seed_count"], 2)
        self.assertEqual(heir["by_deleted_seed_count"][1]["sign_counts"], {"negative": 3, "tie": 0, "positive": 5})

    def test_all_three_pinned_input_paths_reject_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mutated.json"
            for arg, source in (("trace", leverage.harm_order.SOURCE), ("harm_path", leverage.HARM_PATH),
                                ("score_path", leverage.SCORE_PATH)):
                path.write_bytes(source.read_bytes() + b" ")
                with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                    leverage.replay(**{arg: path})

    def test_cli_byte_replays_without_engine_and_refuses_overwrite(self):
        call = [sys.executable, "-m", "validation.regime_deprivation_prospective.seed_leverage"]
        actual = subprocess.run(call, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(actual, REPORT.read_bytes())
        check_no_engine = (
            "import sys;"
            "from validation.regime_deprivation_prospective import seed_leverage;"
            "seed_leverage.replay();"
            "assert not any(name.startswith('institutional_lab') for name in sys.modules)"
        )
        subprocess.run([sys.executable, "-c", check_no_engine], cwd=ROOT, check=True)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "exists"
            output.write_bytes(b"keep")
            denied = subprocess.run(call + ["--output", str(output)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(denied.returncode, 0)
            self.assertEqual(output.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
