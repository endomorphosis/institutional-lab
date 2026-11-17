"""Retrospective composition audit: algebra and retained-source regressions."""
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.residential_mobility import composition_audit as m
from empirical.residential_mobility.shrinkage import score_panel

class CompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.older,_ = m.load_calibration()
        cls.prior,_ = m.load_state_prior()
        blobs=m.load_verified(m.ROOT)
        cls.target=m.extract_panel(blobs['acsdt1y2024-b07001.dat'],blobs['B07001.json'])
        fit=m.calibrate(cls.older,cls.prior)
        cls.models=m.blend_baselines(cls.prior,F(fit['state_weight']))
        cls.result=m.audit(cls.models,cls.prior,cls.target)

    def test_weights_exact_complete_and_national_row_ignored(self):
        weights=m.cell_weights(self.prior)
        self.assertEqual(len(weights),765)
        self.assertEqual(sum(weights.values()),1)
        self.assertTrue(all(v>0 for v in weights.values()))
        self.assertEqual(weights,m.cell_weights({s:self.prior[s] for s in m.STATES}))
        with self.assertRaises(KeyError):
            m.cell_weights({s:self.prior[s] for s in m.STATES[1:]})

    def test_target_weighting_reproduces_existing_scores(self):
        previous=score_panel(self.models,self.target)['score_summaries']['target_state_and_age']
        for method in m.METHODS:
            for metric in m.METRICS:
                self.assertAlmostEqual(self.result['scores'][method][metric]['target_population'],
                                       previous[method][metric],places=15)

    def test_identical_composition_zero_shift(self):
        result=m.audit(self.models,self.target,self.target)
        self.assertEqual(result['weight_total_variation'],0)
        for method in m.METHODS:
            for metric in m.METRICS:
                self.assertEqual(result['composition_only_shifts'][method][metric],
                                 dict(target_minus_prior=0.,absolute_shift_bound=0.))

    def test_shift_identity_and_bound(self):
        for method in m.METHODS:
            for metric in m.METRICS:
                score=self.result['scores'][method][metric]
                shift=self.result['composition_only_shifts'][method][metric]
                self.assertAlmostEqual(score['target_population']-score['prior_population'],
                                       shift['target_minus_prior'],places=15)
                self.assertLessEqual(abs(shift['target_minus_prior']),
                                     shift['absolute_shift_bound'])

    def test_retained_report_reproduces(self):
        path=Path(__file__).resolve().parents[2]/'validation/residential_mobility_composition/report.json'
        self.assertEqual(m.evaluate(),json.loads(path.read_text()))

    def test_comparison_is_not_refit(self):
        for label in ('prior_population','target_population'):
            for metric in m.METRICS:
                scores=self.result['scores']
                self.assertAlmostEqual(self.result['calibrated_minus_state_age'][label][metric],
                                       scores['calibrated_blend'][metric][label]
                                       -scores['state_age'][metric][label],places=15)
