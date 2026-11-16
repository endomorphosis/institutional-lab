from fractions import Fraction as F
import unittest
from empirical.residential_mobility.weighting_audit import audit, cell_weights, SCHEMES
from empirical.residential_mobility.shrinkage import load_calibration, _panel_counts
from empirical.residential_mobility.geographic import load_state_prior, STATES
from empirical.residential_mobility.ingest import AGES

class WeightingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=load_calibration()[0]; cls.obs=load_state_prior()[0]
        cls.counts=_panel_counts(cls.obs); cls.report=audit(cls.old,cls.obs)
    def test_normalized(self):
        for scheme in SCHEMES:
            ws=cell_weights(self.counts,scheme)
            self.assertEqual(sum(ws.values()),1)
            self.assertEqual(len(ws),765)
            self.assertTrue(all(w>0 for w in ws.values()))
    def test_equal_state(self):
        for scheme in ('equal_state','equal_state_age'):
            ws=cell_weights(self.counts,scheme)
            for s in STATES: self.assertEqual(sum(ws[s,a] for a in AGES),F(1,51))
    def test_equal_cells(self):
        self.assertEqual(set(cell_weights(self.counts,'equal_state_age').values()),{F(1,765)})
    def test_invalid(self):
        with self.assertRaises(ValueError): cell_weights(self.counts,'unknown')
    def test_own_objective_optimal(self):
        for scheme,row in self.report['results'].items():
            self.assertEqual(F(row['calibration_regrets'][scheme]),0)
            self.assertTrue(all(F(x)>=0 for x in row['calibration_regrets'].values()))
    def test_identity(self):
        report=audit(self.old,self.old)
        for row in report['results'].values():
            self.assertEqual(F(row['state_weight_decimal']),1)
