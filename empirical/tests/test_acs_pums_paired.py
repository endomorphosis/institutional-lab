import copy
from fractions import Fraction as F
import json
import unittest

from validation.acs_pums_paired import assay


class PairedPUMS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.target = json.loads((assay.HERE/'aggregates.json').read_bytes())
        cls.models, _ = assay.prior_predictions()
        cls.official = assay.VERIFICATION.read_bytes()

    def test_replay_and_empirical_scope(self):
        obj = assay.evaluate()
        self.assertEqual(assay.encode(obj), (assay.HERE/'report.json').read_bytes())
        out = obj['analysis']
        self.assertEqual(out['eligible_records'], 44_088)
        self.assertEqual(out['gq_eligible_records'], 2_613)
        self.assertAlmostEqual(out['state_minus_blend']['estimate'], 0.00003325201068423293, places=16)
        self.assertAlmostEqual(out['state_minus_blend']['standard_error'], 0.00002361063836023139, places=16)
        self.assertLess(out['normal_interval_90'][0], 0)
        self.assertGreater(out['normal_interval_90'][1], 0)

    def test_crosswalk_and_universe(self):
        cases = [(0, '', '', None), (1, '1', '', 0), (20, '3', '041', 1),
                 (25, '3', '011', 2), (70, '3', '072', 3), (99, '2', '555', 3)]
        for age,mig,origin,expected in cases:
            self.assertEqual(assay.classify(age,mig,origin), expected)
        for fields in [(0,'1',''), (18,'',''), (10,'2','072'), (10,'3','555'),
                       (10,'1','041'), (10,'2','999'), (100,'1','')]:
            with self.assertRaises(ValueError):
                assay.classify(*fields)
        self.assertEqual(assay.collapse(['8/10','1/20','1/20','2/25','1/50']),
                         (F(4,5), F(1,10), F(2,25), F(1,50)))

    def test_signed_replicate_and_fixed_full_estimate(self):
        altered = copy.deepcopy(self.target)
        age = assay.AGES[0]
        self.assertGreater(altered['groups'][age]['mass'][3][1], 0)
        altered['groups'][age]['mass'][3][1] = -1
        out = assay.report(altered, self.models, self.official)
        saved = json.loads((assay.HERE/'report.json').read_bytes())['analysis']
        self.assertEqual(out['replicate_differences'][0], saved['replicate_differences'][0])
        self.assertNotEqual(out['replicate_differences'][1], saved['replicate_differences'][1])
        self.assertEqual(out['replicate_differences'][2:], saved['replicate_differences'][2:])
        self.assertNotEqual(out['state_minus_blend']['standard_error'],
                            saved['state_minus_blend']['standard_error'])

    def test_identical_predictions_do_not_manufacture_uncertainty(self):
        equal = {a:(state,state) for a,(state,_) in self.models.items()}
        out = assay.report(self.target, equal, self.official)
        self.assertEqual(out['replicate_differences'], ['0']*81)
        self.assertTrue(out['estimated_variance_zero'])

    def test_reject_missing_replication_nonpositive_denominator_bad_verify(self):
        for bad in ('missing', 'empty', 'verify'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                altered = copy.deepcopy(self.target)
                if bad == 'missing':
                    altered['groups'][assay.AGES[0]]['mass'][0].pop()
                elif bad == 'empty':
                    for cat in altered['groups'][assay.AGES[0]]['mass']:
                        cat[2] = -1
                else:
                    altered['checks']['all'][0] += 1
                assay.report(altered, self.models, self.official)
