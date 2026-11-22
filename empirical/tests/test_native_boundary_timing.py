import unittest
from pathlib import Path

from validation.native_boundary_timing.assay import evaluate, render, shadow
from validation.native_boundary_timing.independent_review import review


class NativeBoundaryTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = evaluate()

    def test_frozen_replay(self):
        report = Path(__file__).resolve().parents[2]/'validation/native_boundary_timing/report.json'
        self.assertEqual(render(self.report)+'\n', report.read_text())
        review()

    def test_release_and_calendar_interact(self):
        s = self.report['summary']['all']
        # The same opening observation matches the first, not the second,
        # appointment batch when published without a wait.
        self.assertEqual(s['opening'][0]['by_window'][0], 8)
        self.assertEqual(s['opening'][1]['by_window'][0], 0)
        self.assertEqual(s['next'][1]['by_window'][1], 8)
        self.assertEqual([r['total_delta'] for r in s['opening']], [8, 4])
        self.assertEqual([r['total_delta'] for r in s['next']], [0, 12])

    def test_unavailable_bulletin_is_not_neutral(self):
        r = shadow([1, None, 1, 1, 1, 1, 1], 0, [0, 2, 1, 0, 0, 0, 0])
        a, b, c = r['windows'][:3]
        self.assertEqual(a['pending'], ['shadow_0', 'shadow_1'])
        self.assertEqual(b['decisions'], dict.fromkeys(('shadow_0', 'shadow_1', 'shadow_2'), 'no_bulletin'))
        self.assertFalse(b['pending'])
        self.assertEqual(c['admitted'], ['shadow_0'])
        self.assertEqual(r['spending'], 1)

    def test_vintage_zero_is_preopening_not_lookahead(self):
        r = shadow([999]*7, 1, [3, 0, 0, 0, 0, 0, 0])
        self.assertEqual(r['windows'][0]['vintage'], 0)
        self.assertEqual(r['inside'], ['shadow_0'])

    def test_invalid_schedule(self):
        for lag, offers, slots in ((-1, [0]*7, [1]*7), (2, [0]*7, [1]*7),
                                  (1, [True]*7, [1]*7), (0, [0]*7, [1]*6),
                                  (0, [0]*7, [False]*7)):
            with self.subTest(lag=lag, offers=offers, slots=slots), self.assertRaises(ValueError):
                shadow(offers, lag, slots)
