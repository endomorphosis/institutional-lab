from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from empirical.htops_joint_hardship import completion as assay


class HardshipCompletionTests(unittest.TestCase):
    def test_fractional_solution_bounds_all_integer_assignments_in_small_fixtures(self):
        def choices(pattern):
            return [k for k in assay.BINARY
                    if all(x == y or x == "missing" for x, y in zip(pattern, k, strict=True))]

        missing = [key for key in assay.ORDER if "missing" in key]
        for base in product((1, 3), repeat=4):
            cells = {**dict(zip(assay.BINARY, base, strict=True)), **dict.fromkeys(missing, 1)}
            lo, hi = (assay.gap(assay.complete(cells, upward)[0]) for upward in (False, True))
            scores = []
            for completion in product(*map(choices, missing)):
                table = dict(zip(assay.BINARY, base, strict=True))
                for k in completion:
                    table[k] += 1
                scores.append(assay.gap(table))
            self.assertLessEqual(lo, min(scores))
            self.assertGreaterEqual(hi, max(scores))

    def test_odd_weight_split_is_not_an_atomic_minimum(self):
        cells = dict.fromkeys(assay.ORDER, 0)
        cells["no", "no"], cells["yes", "yes"], cells["missing", "missing"] = 5, 1, 3
        table, split = assay.complete(cells, False)
        self.assertEqual(split, F(3, 2))
        self.assertEqual(assay.gap(table), F(11, 324))
        self.assertTrue(all(assay.gap(table) < assay.gap(assay.complete(cells, False, s)[0])
                            for s in (0, 3)))

    def test_pinned_replay_contains_opposite_sign_integer_witnesses(self):
        raw = assay.SOURCE.read_bytes()
        result = assay.build(raw)
        encoded = json.loads(json.dumps(result, default=str))
        self.assertEqual(encoded, json.loads(Path(assay.__file__).with_name(
            "completion_report.json").read_text()))
        self.assertTrue(result["both_gap_signs_attainable_with_whole_household_completions"])
        self.assertFalse(result["fractional_bounds_certify_strict_positive_gap"])
        lo, hi = (result["whole_pattern_witnesses"][k] for k in ("lower", "upper"))
        self.assertLess(lo["joint_minus_product"], 0)
        self.assertGreater(hi["joint_minus_product"], 0)
        self.assertEqual(hi["joint_minus_product"],
                         result["fractional_mass_extrema"]["upper"]["joint_minus_product"])
        self.assertTrue(all(w.denominator == 1 for row in (lo, hi)
                            for w in row["completed_scaled_weight"].values()))
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(raw + b"\n")
