from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement
import json
from pathlib import Path
from statistics import median
import unittest

from empirical.nsw_housing_register import deadlines


class NSWPlacementDeadlineTests(unittest.TestCase):
    def test_witnesses_and_bounds_match_enumerated_sorted_wait_samples(self):
        for n in range(1, 6):
            for t in range(5):
                feasible = defaultdict(list)
                for sample in combinations_with_replacement(range(6), n):
                    m = F(median(sample))
                    if m.denominator == 1 and m <= 2:
                        feasible[m].append(sum(w <= t for w in sample))
                for m, counts in feasible.items():
                    low, high = deadlines.deadline_extremes(n, m, t)
                    self.assertEqual([deadlines.by_deadline(h, t) for h in (low, high)],
                                     [min(counts), max(counts)])
                    for h in (low, high):
                        xs = [w for w, k in h for _ in range(k)]
                        self.assertEqual((len(xs), median(xs)), (n, m))

    def test_even_upper_central_threshold_is_inclusive(self):
        for t, expected in ((F(699, 100), 3139), (F(7), 3140), (F(12), 3140)):
            lower, _ = deadlines.deadline_extremes(6278, F(7, 2), t)
            self.assertEqual(deadlines.by_deadline(lower, t), expected)

    def test_exact_pooled_receipt_and_priority_generic_sensitivity(self):
        report = deadlines.report()
        d = report["deadlines_months"][12]
        self.assertEqual(d["pooled_conditional_count_bounds"], [3140, 7267])
        self.assertEqual(d["groups"]["priority"]["generic_median_count_bounds"], [3139, 6278])
        source = Path(deadlines.__file__).with_name("deadline_report.json")
        self.assertEqual(json.loads(json.dumps(report, default=str)), json.loads(source.read_text()))
        with self.assertRaises(ValueError):
            deadlines.deadline_extremes(0, F(7, 2), 12)
