from copy import deepcopy
from fractions import Fraction as F
import json
from unittest import TestCase
from unittest.mock import patch
from empirical.residential_mobility.geographic_transfer import METHODS,fit_fold,predict,evaluate,training_counts
from empirical.residential_mobility.geographic import STATES,load_state_prior
from empirical.residential_mobility.shrinkage import load_calibration
from empirical.residential_mobility.ingest import AGES,GEO_ID,ROOT

class GeographicTransferTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=load_calibration()[0];cls.prior=load_state_prior()[0]

    def test_excluded_and_national_rows_not_read_during_fit(self):
        s=STATES[0];expected=fit_fold(self.old,self.prior,s)
        old,prior=deepcopy(self.old),deepcopy(self.prior)
        for panel in (old,prior):panel[s]=None;panel[GEO_ID]=None
        self.assertEqual(fit_fold(old,prior,s),expected)

    def test_training_data_must_be_complete_and_valid(self):
        for excluded in ('bogus',True):
            with self.assertRaises(ValueError):training_counts(self.old,excluded)
        old=deepcopy(self.old);del old[STATES[1]]
        with self.assertRaises(ValueError):fit_fold(old,self.prior,STATES[0])
        old=deepcopy(self.old);old[STATES[1]][0]['estimate']=-1
        with self.assertRaises(ValueError):fit_fold(old,self.prior,STATES[0])

    def test_convex_endpoints_and_global_prior_ignored(self):
        s=STATES[0];p=predict(self.prior,s,F(1),F(0))
        self.assertEqual(p['crossfit'],p['state_age'])
        self.assertEqual(p['global_weight_rest_prior'],p['rest_national_age'])
        altered=deepcopy(self.prior);altered[GEO_ID]=None
        self.assertEqual(predict(altered,s,F(1),F(0)),p)
        for m in METHODS:
            for a in AGES:
                self.assertEqual(sum(p[m][a].values()),1)
                self.assertTrue(all(v>=0 for v in p[m][a].values()))
        for weight in (True,0.5,F(-1),F(2)):
            with self.assertRaises(ValueError):predict(self.prior,s,weight,F(0))

    def test_retained_report_reproduction_and_coverage(self):
        result=evaluate()
        saved=json.loads((ROOT.parents[1]/'validation/residential_mobility_geographic_transfer/report.json').read_text())
        self.assertEqual(result,saved)
        self.assertEqual(set(result['by_state']),set(STATES))
        for row in result['by_state'].values():
            self.assertEqual(set(row['scores']),set(METHODS))
            self.assertTrue(0<=F(row['state_weight'])<=1)
        for m,counts in result['crossfit_lower_state_counts'].items():
            self.assertTrue(all(0<=n<=51 for n in counts.values()))

    def test_target_replacement_cannot_change_weights(self):
        _,blobs=load_state_prior()
        fake={'acsdt1y2024-b07001.dat':blobs['state_table'],'B07001.json':blobs['metadata']}
        with patch('empirical.residential_mobility.geographic_transfer.load_verified',return_value=fake):
            result=evaluate()
        saved=json.loads((ROOT.parents[1]/'validation/residential_mobility_geographic_transfer/report.json').read_text())
        self.assertEqual(result['global_state_weight'],saved['global_state_weight'])
        self.assertEqual({s:r['state_weight'] for s,r in result['by_state'].items()},
                         {s:r['state_weight'] for s,r in saved['by_state'].items()})
        self.assertEqual(result['summaries']['target_population']['state_age']['excess_brier'],0)

    def test_original_local_baseline_unchanged(self):
        report=json.loads((ROOT.parents[1]/'validation/residential_mobility_geographic_transfer/report.json').read_text())
        original=json.loads((ROOT.parents[1]/'validation/residential_mobility_geographic/retrospective.json').read_text())
        for s in STATES:
            for metric in ('total_variation','excess_brier'):
                self.assertEqual(report['by_state'][s]['scores']['state_age'][metric],
                    original['by_state'][s]['methods']['state_age']['target_age_weighted_scores'][metric])
