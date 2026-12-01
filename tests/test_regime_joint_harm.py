"""Checks for data integrity, sign boundaries, and sharp corner envelopes."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import unittest

from validation.regime_joint_harm import assay


class JointHarmChecks(unittest.TestCase):
    def test_pair_orientation_with_axis_and_joint_changes(self):
        matrix = [[0, 1, 1, 1],
                  [0, 0, 0, 0],
                  [2, 0, 0, 0],
                  [0, 0, 0, 5]]
        expected = {"both": (F(1, 2), F(3, 5)), "death": (F(7, 10), F(7, 10)),
                    "streak": (F(1, 2), F(7, 10)), "either": (F(7, 10), F(4, 5))}
        for corner, score in assay.CORNERS.items():
            self.assertEqual(assay.probabilities(matrix, score), expected[corner])

    def test_entire_integer_scores_and_ecology_grid_matches_vertices(self):
        counts = ((5, -7, 1), (-9, 3, 4))
        scale = 5
        grid = []
        for s, d, p in product(range(scale + 1), repeat=3):
            lo, hi = [s * a + d * b + scale * c for a, b, c in counts]
            grid.append(F((scale - p) * lo + p * hi, scale**2))
        corners = [sum(a * b for a, b in zip(count, score[1:], strict=True))
                   for count, score in product(counts, assay.CORNERS.values())]
        self.assertEqual((min(grid), max(grid)), (min(corners), max(corners)))

    def test_equal_ecology_open_ranking_reversal_under_strict_harm_scores(self):
        vals = assay.build(assay.SOURCE.read_bytes())["comparisons"]["resident_vote"]["open_level"]
        mixed = vals["by_ecology"]["equal_ecology_mix"]
        self.assertEqual(mixed["corner_values"]["both"], F(1, 480))
        self.assertEqual(mixed["corner_values"]["either"], F(-15, 480))
        self.assertEqual(vals["both_if_independent"]["equal_ecology_mix"], F(-967, 115200))
        both, either = (mixed["corner_values"][c] for c in ("both", "either"))
        self.assertEqual(F(99, 100) * both + F(1, 100) * either, F(7, 4000))
        self.assertEqual((both + either) / 2, F(-7, 480))

    def test_receipt_matches_and_no_new_worlds(self):
        report = Path(assay.__file__).with_name("report.json")
        raw = assay.SOURCE.read_bytes()
        out = assay.build(raw)
        self.assertEqual(json.loads(json.dumps(out, default=str)), json.loads(report.read_text()))
        self.assertEqual(out["matched_pairs"], 48)
        self.assertEqual(out["new_worlds"], 0)
        self.assertIs(out["empirical_evidence"], False)
        with self.assertRaises(ValueError):
            assay.build(raw + b"\n")
        rv = out["comparisons"]["resident_vote"]
        self.assertEqual(rv["closed_level"]["any_common_ecology_mix"],
                         {"lower": F(1, 30), "upper": F(9, 80), "classification": "strictly_higher"})
        self.assertEqual(rv["exit_change"]["any_common_ecology_mix"],
                         {"lower": F(-9, 80), "upper": F(-1, 20), "classification": "strictly_lower"})
        self.assertEqual(rv["open_level"]["leave_one_seed_per_ecology_sign_counts"],
                         {"sign_changes": 10, "strictly_lower": 2, "weakly_lower": 4})
