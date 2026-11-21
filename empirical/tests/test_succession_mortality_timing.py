from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.succession_life_table.timing import bounds, evaluate


class SuccessionMortalityTimingTests(unittest.TestCase):
    def test_bounds_match_explicit_assignments(self):
        for start in range(1, 8):
            for left in range(start + 1):
                for right in range(left + 1):
                    possible = {F(n, start) for n in range(start + 1) if left >= n >= right}
                    self.assertEqual(bounds({20: start, 25: left, 30: right}, 20, 27),
                                     (min(possible), max(possible)))

    def test_anchor_collapses_and_invalid_intervals_reject(self):
        table = {20: 10, 25: 8, 30: 7}
        self.assertEqual(bounds(table, 20, 25), (F(4, 5), F(4, 5)))
        for x, y in ((21, 25), (25, 20), (25, 31)):
            with self.assertRaises(ValueError):
                bounds(table, x, y)
        with self.assertRaises(ValueError):
            bounds({20: 0, 25: 0}, 20, 24)
        with self.assertRaises(ValueError):
            bounds({20: 10, 25: 12}, 20, 24)

    def test_reproduce_source_windows(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_life_table/timing_report.json"
        data = evaluate()
        self.assertEqual(data, json.loads(path.read_text()))
        row = next(r for r in data["results"]["1751–1790"]["male"] if r["to_age"] == 67)
        self.assertEqual(tuple(map(F, row["five_year"])), (F(1609, 2775), F(2222, 2775)))
