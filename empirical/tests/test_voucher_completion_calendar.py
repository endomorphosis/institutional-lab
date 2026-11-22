import json
import unittest
from itertools import product
from pathlib import Path

from empirical.voucher_completion.calendar import count_intervals, envelope, report
from empirical.voucher_completion.review import review


class VoucherCompletionCalendarTests(unittest.TestCase):
    def test_retained_report(self):
        path = Path(__file__).parents[1]/'voucher_completion/report.json'
        self.assertEqual(report(), json.loads(path.read_text()))
        review()

    def test_half_tie_rounds_up_and_zero_clamps(self):
        points = [{'day': day, 'tenths_percent': p} for day, p in enumerate((0, 1, 1000))]
        self.assertEqual(count_intervals(2000, points), ((0, 0, 0), (1, 1, 2), (2, 1999, 2000)))

    def test_exact_count_must_round_as_published(self):
        with self.assertRaises(ValueError):
            count_intervals(1000, [{'day': 60, 'tenths_percent': 319, 'completed_count': 32}])

    def test_each_calendar_matches_enumerated_daily_schedules(self):
        bounds = ((1, 1, 2), (3, 2, 3))
        possibilities = [a for a in product(range(4), repeat=4) if
                         1 <= sum(a[:2]) <= 2 and 2 <= sum(a) <= 3]
        for mask in product((0, 1), repeat=4):
            closures = [(d, d) for d, closed in enumerate(mask) if closed]
            losses = [sum(x for x, closed in zip(a, mask, strict=True) if closed) for a in possibilities]
            out = envelope(3, bounds, closures)
            self.assertEqual((out['lower']['overlap'],out['upper']['overlap']), (min(losses),max(losses)))

    def test_union_does_not_double_count(self):
        bounds = ((1, 1, 2), (3, 2, 3))
        self.assertEqual(envelope(3, bounds, [(0, 2), (1, 3)]), envelope(3, bounds, [(0, 3)]))

    def test_invalid_horizons_and_bounds(self):
        for bounds, closures in ((((1, 0, 1),), [(1, 2)]), (((1, 0, 1),), [(1, 0)]),
                                 (((1, 0, 2), (2, 1, 3)), []), ((), [])):
            with self.subTest(bounds=bounds, closures=closures), self.assertRaises(ValueError):
                envelope(3, bounds, closures)
