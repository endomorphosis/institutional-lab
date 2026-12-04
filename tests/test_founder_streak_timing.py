from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from validation.regime_deprivation_prospective import streak_timing as timing

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "validation/regime_deprivation_prospective/streak_timing_report.json"


class FounderStreakTimingTest(unittest.TestCase):
    def test_first_ending_tick_and_missing_break(self):
        for meals, target in {
            "00000---": 2, "0-0000--": 4, "0-0-0---": None, "12012000": 7,
            "--------": None, "00000100": 2, "11111100": 8,
        }.items():
            with self.subTest(meals=meals):
                self.assertEqual(timing.first_ending_tick(meals), target)
        for bad in ("", "00?", "033", None, ["0", "0"]):
            with self.assertRaises(ValueError):
                timing.first_ending_tick(bad)

    def test_exact_prefix_weights_and_weak_boundary(self):
        for counts in product((-1, 0, 1), repeat=3):
            envelope = timing.prefix_envelope(counts, 10)
            low, high = map(Fraction, envelope["sharp_rate_interval"])
            for a, b, c in product(range(1, 6), range(6), range(6)):
                if a >= b >= c:
                    value = Fraction(sum(w * x for w, x in zip((a, b, c), counts)), 10 * (a + b + c))
                    self.assertLessEqual(low, value)
                    self.assertLessEqual(value, high)
            for bound, key in ((low, "minimizing_prefix_end_ticks"), (high, "maximizing_prefix_end_ticks")):
                for tick in envelope[key]:
                    self.assertEqual(Fraction(sum(counts[: tick - 1]), 10 * (tick - 1)), bound)
        self.assertEqual(timing.prefix_envelope([0, 0], 1)["minimizing_prefix_end_ticks"], [2, 3])
        for counts, denominator in (([], 1), ([1.0], 1), ([1], 0), ([1], True)):
            with self.assertRaises(ValueError):
                timing.prefix_envelope(counts, denominator)

    def test_independent_raw_founder_tally_tracks_fixed_origin(self):
        # A direct cutoff scanner, not the production first-occurrence or aggregation helper.
        trace = json.loads(timing.harm_order.SOURCE.read_bytes())
        output = json.loads(REPORT.read_bytes())
        scope_counts = Counter()
        for block in trace["blocks"]:
            block_counts = Counter()
            for arm in block["arms"]:
                for (_, site), intake in zip(block["founders"], arm["meals"], strict=True):
                    role = arm["placement"][site]
                    gate = arm["exit_enabled"]
                    for tick in range(2, 9):
                        if "00" in intake[:tick]:
                            block_counts[role, gate, tick] += 1
                            for scope in (block["environment"], "pooled"):
                                scope_counts[scope, role, gate, tick] += 1
            row = next(r for r in output["ecology_seed_block_contrasts"]
                       if (r["environment"], r["seed"]) == (block["environment"], block["seed"]))
            for role in ("resident_vote", "hereditary"):
                expected = [
                    block_counts["neo_monarchy", True, t] - block_counts["neo_monarchy", False, t]
                    - block_counts[role, True, t] + block_counts[role, False, t]
                    for t in range(2, 9)
                ]
                self.assertEqual(row["neo_minus_comparator"][role]["difference_of_changes_counts_by_tick"],
                                 expected)
        for scope, value in output["scopes"].items():
            denominator = 960 if scope == "pooled" else 480
            self.assertEqual(value["founder_pairs_per_origin"], denominator)
            for role, entry in value["origin_counts"].items():
                for gate, mode in enumerate(("off", "on")):
                    expected = [scope_counts[scope, role, bool(gate), tick] for tick in range(2, 9)]
                    self.assertEqual(entry[mode]["cumulative_streak_count_by_tick"], expected)
                    self.assertEqual(entry[mode]["first_streak_count_by_tick"],
                                     [b - a for a, b in zip([0, *expected[:-1]], expected, strict=True)])
                    self.assertEqual(entry[mode]["no_observed_streak_count"], denominator - expected[-1])

    def test_retained_landmarks_and_prior_harm_endpoint(self):
        result = json.loads(REPORT.read_bytes())
        prior = json.loads(REPORT.with_name("harm_order_report.json").read_bytes())
        pooled = result["scopes"]["pooled"]["neo_minus_comparator"]
        self.assertEqual(pooled["resident_vote"]["difference_of_changes_counts_by_tick"], [0, 0, 1, -4, -9, -19, -44])
        self.assertEqual(pooled["hereditary"]["difference_of_changes_counts_by_tick"], [0, 0, 1, -9, -14, 16, 28])
        self.assertEqual(pooled["resident_vote"]["nonincreasing_cutoff_weight_envelope"]["sharp_count_interval"],
                         ["-75/7", "1/3"])
        self.assertEqual(pooled["hereditary"]["nonincreasing_cutoff_weight_envelope"]["sharp_count_interval"],
                         ["-22/5", "22/7"])
        for scope, data in result["scopes"].items():
            for role, contrast in data["neo_minus_comparator"].items():
                self.assertEqual(contrast["difference_of_changes_counts_by_tick"][-1],
                                 prior["scopes"][scope]["neo_minus_comparator"][role]
                                      ["difference_of_changes_counts"]["streak"])

    def test_trace_tampering_fails_before_reduction(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "changed.json"
            path.write_bytes(timing.harm_order.SOURCE.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                timing.replay(path)

    def test_cli_byte_replay_without_engine_and_no_overwrite(self):
        cmd = [sys.executable, "-m", "validation.regime_deprivation_prospective.streak_timing"]
        via_cli = subprocess.run(cmd, cwd=ROOT, capture_output=True, check=True).stdout
        self.assertEqual(via_cli, REPORT.read_bytes())
        code = (
            "import sys; from validation.regime_deprivation_prospective import streak_timing; "
            "streak_timing.replay(); "
            "assert not any(name.startswith('institutional_lab') for name in sys.modules)"
        )
        subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, check=True)
        denied = subprocess.run(cmd + ["--output", str(REPORT)], cwd=ROOT, capture_output=True)
        self.assertNotEqual(denied.returncode, 0)
        self.assertEqual(via_cli, REPORT.read_bytes())


if __name__ == "__main__":
    unittest.main()
