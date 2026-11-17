import copy
from decimal import Decimal as D, localcontext, ROUND_DOWN
from fractions import Fraction as F
import json
import math
from pathlib import Path
import unittest
from unittest.mock import patch
from empirical.pums_mobility import log_score as l, transfer, age_profile


def fixture():
    models = {'prior_age': {a:F(i+1,20) for i,a in enumerate(l.AGES)},
              'prior_pooled': {a:F(1,3) for a in l.AGES}}
    groups = {a: {'numerator': [10+i]+[10+i+(k%3) for k in range(80)],
                  'denominator': [100]+[100+(k%4)*(i+1) for k in range(80)]}
              for i,a in enumerate(l.AGES)}
    return models, groups


class LogScoreTests(unittest.TestCase):
    def test_independent_float_scores_and_target_replication(self):
        models, groups = fixture()
        before = copy.deepcopy((models, groups))
        report = l.score(models, groups)
        self.assertEqual((models,groups), before)
        for label in ('target_population','equal_age'):
            differences=[]
            for k in range(81):
                total=sum(g['denominator'][k] for g in groups.values())
                losses={m:sum((groups[a]['denominator'][k]/total if label=='target_population' else 1/15)
                             *(-groups[a]['numerator'][k]/groups[a]['denominator'][k]*math.log(float(p))
                               -(1-groups[a]['numerator'][k]/groups[a]['denominator'][k])*math.log1p(-float(p)))
                             for a,p in preds.items()) for m,preds in models.items()}
                differences.append(losses['prior_age']-losses['prior_pooled'])
            expected_variance=4/80*sum((v-differences[0])**2 for v in differences[1:])
            result=report['summaries'][label]
            for got, want in zip(result['full_and_target_replicate_differences'], differences):
                self.assertAlmostEqual(float(got), want, places=14)
            self.assertAlmostEqual(float(result['age_minus_pooled']['variance']), expected_variance, places=15)

    def test_equal_predictions_zero_contrast(self):
        models,groups=fixture();models['prior_age']=models['prior_pooled'].copy()
        for result in l.score(models,groups)['summaries'].values():
            self.assertEqual(D(result['age_minus_pooled']['estimate']),0)
            self.assertEqual(D(result['age_minus_pooled']['variance']),0)

    def test_endpoint_predictions_rejected_without_smoothing(self):
        for p in (F(0),F(1),F(-1,3),F(4,3),True,0.5):
            models,groups=fixture();models['prior_age'][l.AGES[0]]=p
            with self.assertRaises(ValueError):l.score(models,groups)

    def test_signed_replicates_retained_and_full_values_validated(self):
        models,groups=fixture();a=l.AGES[0]
        groups[a]['numerator'][1]=-5;groups[a]['numerator'][2]=105
        r=l.score(models,groups)
        self.assertEqual(r['target_full_and_replicate_shares_outside_unit_interval'],2)
        clipped=copy.deepcopy(groups);clipped[a]['numerator'][1]=0;clipped[a]['numerator'][2]=100
        self.assertNotEqual(r,l.score(models,clipped))
        for n,den in ((-1,100),(101,100),(1,0),(True,100),(1,100.0)):
            bad=copy.deepcopy(groups);bad[a]['numerator'][0]=n;bad[a]['denominator'][0]=den
            with self.assertRaises(ValueError):l.score(models,bad)
        groups[a]['numerator'].pop()
        with self.assertRaises(ValueError):l.score(models,groups)

    def test_context_independence(self):
        models,groups=fixture();expected=l.score(models,groups)
        with localcontext() as ctx:
            ctx.prec=8;ctx.rounding=ROUND_DOWN
            self.assertEqual(l.score(models,groups),expected)

    def test_fit_precedes_target_read(self):
        events=[];original=transfer.fit
        def fit(groups):events.append('fit');return original(groups)
        def target(*args):
            self.assertEqual(events,['fit']);raise RuntimeError('target reached')
        with patch.object(transfer,'fit',fit),patch.object(age_profile,'load_inputs',target):
            with self.assertRaisesRegex(RuntimeError,'target reached'):l.evaluate()

    def test_retained_report_and_predictions(self):
        r=l.evaluate();p=Path(__file__).resolve().parents[2]/'validation/pums_mobility_log_score/report.json'
        self.assertEqual(r,json.loads(p.read_text()))
        brier=transfer.evaluate()
        self.assertEqual(r['predictions'],brier['predictions'])
        self.assertEqual(r['target_aggregate_sha256'],brier['target_aggregate_sha256'])
        for s in r['evaluation']['summaries'].values():self.assertLess(D(s['age_minus_pooled']['estimate']),0)
