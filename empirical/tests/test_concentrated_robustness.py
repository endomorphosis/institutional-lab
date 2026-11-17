"""Source-reproduction checks for a declared adversarial scenario."""
import json
from pathlib import Path
import unittest
from empirical.residential_mobility.concentrated_robustness import evaluate,decimal50
from fractions import Fraction as F

class ConcentratedRobustnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=evaluate()
        cls.validation=Path(__file__).resolve().parents[2]/'validation'

    def test_retained_report(self):
        self.assertEqual(self.result,json.loads((self.validation/
            'residential_mobility_concentrated_robustness/report.json').read_text()))

    def test_same_unperturbed_comparison(self):
        previous=json.loads((self.validation/
            'residential_mobility_outcome_robustness/report.json').read_text())
        self.assertEqual(self.result['baseline_blend_minus_local_brier'],
                         previous['results'][0]['minimum_blend_minus_local_brier'])
        self.assertEqual(self.result['state_weight'],previous['state_weight'])
        self.assertEqual(self.result['source_sha256'],previous['source_sha256'])
        # Any feasible common-radius perturbation is feasible with that global budget.
        reversing=[F(row['per_cell_total_variation_radius']) for row in previous['results']
                   if row['local_strictly_better_for_some_allowed_outcomes']]
        self.assertLessEqual(self.result['minimum_population_weighted_tv_to_tie'],
                             float(min(reversing)))

    def test_exact_certificate_and_scope(self):
        r=self.result
        self.assertTrue(r['exact_tie_and_dual_bound_verified'])
        self.assertGreater(r['minimum_population_weighted_tv_to_tie'],0)
        self.assertGreater(r['dual_shadow_price'],0)
        self.assertTrue(0<r['changed_cells']<=765)
        self.assertGreaterEqual(r['used_transfer_segments'],r['changed_cells'])
        self.assertLessEqual(r['used_transfer_segments'],r['available_transfer_segments'])

    def test_decimal_conversion(self):
        self.assertEqual(decimal50(F(1,8)),'0.125')
        self.assertEqual(len(decimal50(F(1,3)).split('.')[1]),50)
