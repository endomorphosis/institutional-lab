"""Prior-only predictions and target-only SDR, not total forecast uncertainty."""
import copy
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from empirical.pums_mobility import transfer as t

class TransferTests(unittest.TestCase):
    def test_brier_and_difference_identity(self):
        for p,q,r in ((F(1,3),F(2,5),F(3,4)),(F(0),F(1),F(1,2))):
            oracle=r*((1-p)**2+(1-p)**2)+(1-r)*(p*p+p*p)
            self.assertEqual(t.brier(p,r),oracle)
            self.assertEqual(t.brier(p,r)-t.brier(q,r),2*(p*p-q*q)-4*(p-q)*r)

    def test_fit_uses_full_prior_only_and_is_nonmutating(self):
        prior,_,_=t.load_prior()
        before=copy.deepcopy(prior)
        models=t.fit(prior)
        for g in prior.values():
            g['numerator'][1:]=[0]*80
            g['denominator'][1:]=[1]*80
        self.assertEqual(models,t.fit(prior))
        for a in t.AGES:
            self.assertEqual(models['prior_age'][a],F(before[a]['numerator'][0],before[a]['denominator'][0]))

    def test_target_read_after_fit(self):
        events=[]
        original=t.fit
        def fit(groups):
            events.append('fit');return original(groups)
        def target(*args):
            self.assertEqual(events,['fit']);raise RuntimeError('target reached')
        with patch.object(t,'fit',fit),patch.object(t.age_profile,'load_inputs',target):
            with self.assertRaisesRegex(RuntimeError,'target reached'):t.evaluate()

    def test_composition_reweighted_in_each_replicate(self):
        groups={a:{'denominator':[100]+[200 if i==0 else 100]*80,
                   'numerator':[10]+[21 if i==0 else 10]*80} for i,a in enumerate(t.AGES)}
        models={'prior_age':{a:F(i+1,20) for i,a in enumerate(t.AGES)},
                'prior_pooled':{a:F(1,5) for a in t.AGES}}
        result=t.score(models,groups)
        diffs={a:t.brier(models['prior_age'][a],F(groups[a]['numerator'][1],groups[a]['denominator'][1]))-t.brier(F(1,5),F(groups[a]['numerator'][1],groups[a]['denominator'][1])) for a in t.AGES}
        expected=sum(F(groups[a]['denominator'][1],1600)*diffs[a] for a in t.AGES)
        actual=F(result['summaries']['target_population']['full_and_replicate_differences'][1])
        self.assertEqual(actual,expected)
        self.assertNotEqual(actual,sum(diffs.values())/15)

    def test_prior_verification_and_report(self):
        prior,checks,_=t.load_prior()
        self.assertEqual(len(prior),15)
        for check in checks.values():
            self.assertEqual(check['computed']['estimate'],check['published_estimate'])
            self.assertLessEqual(abs(check['computed']['standard_error']-check['published_se']),.5)
        report=t.evaluate()
        path=Path(__file__).resolve().parents[2]/'validation/pums_mobility_transfer/report.json'
        self.assertEqual(report,json.loads(path.read_text()))
        for result in report['evaluation']['summaries'].values():
            values=list(map(F,result['full_and_replicate_differences']))
            self.assertEqual(len(values),81)
            self.assertEqual(t.target_sdr(values),result['age_minus_pooled'])

    def test_bad_prior_identity_and_source(self):
        pooled=json.loads((t.PRIOR/'aggregates.json').read_text())
        ages=json.loads((t.PRIOR/'age_aggregates.json').read_text())
        pooled['year']=2024
        with self.assertRaisesRegex(ValueError,'identity'):t.validate_prior(pooled,ages)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'wrong.zip';path.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError,'integrity'):t.load_prior(source_zip=path)
