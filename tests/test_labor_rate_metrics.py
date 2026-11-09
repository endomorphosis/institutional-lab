from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.labor_rate_metrics import labor_rates
from empirical.v24.labor_rate_metrics import evaluate,summarize,ALL_METHODS,RATE_NAMES
from empirical.v24.rolling_share_forecast import evaluate as rolling
from empirical.v24.share_trend_forecast import evaluate as trend
from empirical.v22.evaluate import ROOT

class LaborRateTests(unittest.TestCase):
    def test_definitions_undefined_and_guards(self):
        self.assertEqual(labor_rates((F(3,5),F(1,20),F(7,20))),dict(unemployment_rate='1/13',labor_force_participation='13/20',employment_population_ratio='3/5'))
        self.assertIsNone(labor_rates((0,0,1))['unemployment_rate'])
        self.assertEqual(labor_rates((0,1,0))['unemployment_rate'],'1')
        # Derived exact shares can exceed the source-input 128-bit denominator.
        r=labor_rates((F(1,2**200),F(1,2**200),1-F(1,2**199)))
        self.assertEqual(r['unemployment_rate'],'1/2')
        for shares in ((True,0,0),(.5,.5,0),(1,1,1),(-1,1,1),(F(1,2**12001),0,1-F(1,2**12001))):
            with self.assertRaises(ValueError):labor_rates(shares)
        observed=labor_rates((F(1,2),F(1,4),F(1,4)))
        prediction={m:dict(observed) for m in ALL_METHODS};prediction['share_trend']=labor_rates((0,0,1))
        summary=summarize([dict(origin_month='x',observed_rates=observed,predicted_rates=prediction)])
        rates=summary['rates']['unemployment_rate']
        self.assertFalse(rates['identical_scored_origin_sets'])
        self.assertIsNone(rates['models']['share_trend']['mean_absolute_error'])
        self.assertEqual(rates['models']['share_trend']['unscored_origins'],['x'])
        self.assertEqual(summary['rates']['labor_force_participation']['models']['share_trend']['scored_origin_count'],1)

    def test_direct_ratio_oracle_and_alignment(self):
        path=ROOT/'sources/monthly.csv';result=evaluate(path);base=rolling(path);extra=trend(path)
        def oracle(values):
            e,u,n=map(F,values)
            return dict(unemployment_rate=u/(e+u),labor_force_participation=(e+u)/(e+u+n),employment_population_ratio=e/(e+u+n))
        for h,group in result['by_horizon'].items():
            for actual,old,t in zip(group['endpoints'],base['by_horizon'][h]['endpoints'],extra['by_horizon'][h]['endpoints']):
                self.assertEqual(actual['origin_month'],old['origin_month']);self.assertEqual(actual['target_month'],t['target_month'])
                for key,value in oracle(old['observed_shares']).items():self.assertEqual(F(actual['observed_rates'][key]),value)
                shares=dict(old['predicted_shares'],share_trend=t['trend']['forecast_shares'])
                for m,p in shares.items():
                    for key,value in oracle(p).items():self.assertEqual(F(actual['predicted_rates'][m][key]),value)
            for rate in RATE_NAMES:
                self.assertTrue(group['summary']['rates'][rate]['identical_scored_origin_sets'])
                for m in ALL_METHODS:
                    errors=[F(r['predicted_rates'][m][rate])-F(r['observed_rates'][rate]) for r in group['endpoints']]
                    self.assertEqual(F(group['summary']['rates'][rate]['models'][m]['mean_absolute_error']),sum(map(abs,errors))/len(errors))
                    self.assertEqual(F(group['summary']['rates'][rate]['models'][m]['mean_signed_error']),sum(errors)/len(errors))

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/labor_rate_metrics/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.labor_rate_metrics','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
