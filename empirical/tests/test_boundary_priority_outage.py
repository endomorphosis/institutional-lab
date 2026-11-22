import unittest
from pathlib import Path

from validation.boundary_priority_outage.assay import evaluate, render, ROSTERS
from validation.boundary_priority_outage.independent_review import review
from validation.native_boundary_timing.assay import shadow


class BoundaryPriorityOutageTests(unittest.TestCase):
    def test_report_and_independent_review(self):
        path = Path(__file__).parents[2]/'validation/boundary_priority_outage/report.json'
        self.assertEqual(render(evaluate())+'\n', path.read_text())
        review()

    def test_held_application_cannot_use_missing_bulletin_slot(self):
        run = shadow([1, None, 1, 0, 0, 0, 0], 0, [0, 2, 1, 1, 0, 0, 0],
                     starts=ROSTERS['staggered'], retain_on_missing=True)
        w = run['windows'][1]
        self.assertEqual((w['slots'], w['admitted'], w['pending']), (2, [], ['shadow_1']))
        self.assertEqual(w['decisions']['shadow_1'], 'priority_held')
        self.assertEqual(run['inside'], ['shadow_0', 'shadow_1'])
        self.assertEqual(run['spending'], 2)

    def test_held_rank_expires_at_terminal_unavailable_window(self):
        run = shadow([1]*6+[None], 0, [0]*6+[2], retain_on_missing=True)
        w = run['windows'][-1]
        self.assertEqual(w['decisions']['shadow_0'], 'deadline_no_bulletin')
        self.assertEqual(w['pending'], [])
        self.assertEqual(run['spending'], 0)

    def test_invalid_starts_and_policy(self):
        for opts in (dict(starts={}), dict(starts=dict(shadow_0=0, shadow_1=1, shadow_2=3)),
                     dict(retain_on_missing=1)):
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                shadow([0]*7, 0, [0]*7, **opts)
