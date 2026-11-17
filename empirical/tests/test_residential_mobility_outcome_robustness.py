"""Sensitivity arithmetic only; uncertainty radii are not data estimates."""
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.residential_mobility import outcome_robustness as m
from empirical.residential_mobility.temporal import _score

class OutcomeRobustnessTests(unittest.TestCase):
    def test_zero_radius_matches_brier_difference(self):
        p=dict(zip(m.CATS,[F(1,2),F(1,4),F(1,8),F(1,8),F(0)]))
        q=dict(zip(m.CATS,[F(1,4)]*4+[F(0)]))
        r=dict(zip(m.CATS,[F(1,5)]*5))
        expected=_score(p,r)['excess_brier']-_score(q,r)['excess_brier']
        self.assertEqual(m.difference_bounds(p,q,r,F(0)),(expected,expected))

    def test_identical_models_always_zero(self):
        p={c:F(1,5) for c in m.CATS}
        for radius in m.RADII:
            self.assertEqual(m.difference_bounds(p,p,p,radius),(0,0))

    def test_radius_one_reaches_vertex_extrema(self):
        p=dict(zip(m.CATS,[F(1),F(0),F(0),F(0),F(0)]))
        q=dict(zip(m.CATS,[F(0),F(1),F(0),F(0),F(0)]))
        r={c:F(1,5) for c in m.CATS}
        self.assertEqual(m.difference_bounds(p,q,r,F(1)),(-2,2))

    def test_retained_report_and_nested_intervals(self):
        result=m.evaluate()
        path=Path(__file__).resolve().parents[2]/'validation/residential_mobility_outcome_robustness/report.json'
        self.assertEqual(result,json.loads(path.read_text()))
        intervals=result['results']
        self.assertEqual(result['cell_count'],765)
        for prev,nxt in zip(intervals,intervals[1:]):
            self.assertLessEqual(nxt['minimum_blend_minus_local_brier'],
                                 prev['minimum_blend_minus_local_brier'])
            self.assertGreaterEqual(nxt['maximum_blend_minus_local_brier'],
                                    prev['maximum_blend_minus_local_brier'])
        baseline=intervals[0]
        self.assertEqual(baseline['minimum_blend_minus_local_brier'],
                         baseline['maximum_blend_minus_local_brier'])
        original=json.loads((path.parents[1]/'residential_mobility_composition/report.json').read_text())
        self.assertEqual(baseline['minimum_blend_minus_local_brier'],
                         original['audit']['calibrated_minus_state_age']['target_population']['excess_brier'])
