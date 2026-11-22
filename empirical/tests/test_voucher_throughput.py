import json
import unittest
from itertools import product
from pathlib import Path

from empirical.voucher_completion.throughput import expand, extrema, feasible, report, smallest_cap
from empirical.voucher_completion.throughput_review import review


class VoucherThroughputTests(unittest.TestCase):
    def test_report_and_independent_review(self):
        p = Path(__file__).parents[1]/'voucher_completion/throughput_report.json'
        self.assertEqual(report(), json.loads(p.read_text()))
        review()

    def test_all_toy_calendars_by_exhaustion(self):
        bounds = ((1, 1, 2), (3, 2, 3))
        self.assertEqual(smallest_cap(bounds), 1)
        for cap in range(4):
            paths = [a for a in product(range(cap+1), repeat=4) if
                     1 <= sum(a[:2]) <= 2 and 2 <= sum(a) <= 3]
            self.assertEqual(feasible(bounds, cap), bool(paths))
            for close in product((False, True), repeat=4):
                windows = [(i, i) for i, yes in enumerate(close) if yes]
                r = extrema(3, bounds, windows, cap)
                if not paths:
                    self.assertIsNone(r)
                    continue
                scores = [sum(x for x, blocked in zip(a, close, strict=True) if blocked) for a in paths]
                self.assertEqual((r['lower']['overlap'], r['upper']['overlap']), (min(scores), max(scores)))
                for w in r.values():
                    restored = dict(expand(bounds, windows, cap, w))
                    self.assertIn(tuple(restored.get(t, 0) for t in range(4)), paths)

    def test_reachability_not_just_binwise_ranges(self):
        bounds = ((0, 0, 5), (1, 5, 10), (2, 10, 15))
        self.assertFalse(feasible(bounds, 3))
        self.assertTrue(feasible(bounds, 4))
        self.assertEqual(smallest_cap(bounds), 4)

    def test_invalid_cap_and_window(self):
        with self.assertRaises(ValueError):
            feasible(((1, 2, 3),), True)
        with self.assertRaises(ValueError):
            extrema(3, ((1, 2, 3),), [(0, 2)], 1)
