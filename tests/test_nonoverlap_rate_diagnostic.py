from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.nonoverlap_rate_diagnostic import phase_panels, evaluate
from empirical.v24.labor_rate_metrics import evaluate as rates, ALL_METHODS, RATE_NAMES
from empirical.v22.evaluate import ROOT

class NonoverlapTests(unittest.TestCase):
    def test_partition_and_independent_scores(self):
        source=rates(ROOT/'sources/monthly.csv');result=evaluate(ROOT/'sources/monthly.csv')
        for h,panels in result['by_horizon'].items():
            rows=source['by_horizon'][h]['endpoints'];by_month={r['origin_month']:r for r in rows}
            self.assertEqual(sorted(o for p in panels for o in p['origins']),sorted(by_month))
            for p in panels:
                months=[int(o[:4])*12+int(o[5:]) for o in p['origins']]
                self.assertTrue(all(b-a>=int(h) for a,b in zip(months,months[1:])))
                for rate in RATE_NAMES:
                    for model,score in p['comparisons'][rate].items():
                        errors=[]
                        for o in p['origins']:
                            r=by_month[o];actual=F(r['observed_rates'][rate])
                            errors.append(abs(F(r['predicted_rates'][model][rate])-actual)-abs(F(r['predicted_rates']['persistence'][rate])-actual))
                        self.assertEqual(F(score['mean_absolute_error_difference']),sum(errors)/len(errors))
                        self.assertEqual(score['wins'],sum(e<0 for e in errors))
                        self.assertEqual(score['ties'],sum(e==0 for e in errors))
                        self.assertEqual(score['losses'],sum(e>0 for e in errors))
                        self.assertEqual(score['scored_origins'],p['origins'])
            self.assertEqual(phase_panels(list(reversed(rows)),int(h)),panels)

    def test_coverage_empty_and_calendar_validation(self):
        observed={r:'1/2' for r in RATE_NAMES};predicted={m:dict(observed) for m in ALL_METHODS}
        predicted['share_trend']['unemployment_rate']=None
        row=dict(origin_month='2024-01',observed_rates=observed,predicted_rates=predicted)
        result=phase_panels([row],12)
        self.assertEqual(len(result),12)
        score=result[0]['comparisons']['unemployment_rate']['share_trend']
        self.assertIsNone(score['mean_absolute_error_difference']);self.assertEqual(score['unscored_origins'],['2024-01'])
        self.assertEqual(result[0]['comparisons']['employment_population_ratio']['share_trend']['ties'],1)
        self.assertIsNone(result[1]['comparisons']['employment_population_ratio']['share_trend']['mean_absolute_error_difference'])
        for h in (True,0,13,1.0):
            with self.assertRaises(ValueError):phase_panels([row],h)
        for origin in ('2024-13','2024-1','0000-01','bad'):
            with self.assertRaises(ValueError):phase_panels([dict(row,origin_month=origin)],1)
        with self.assertRaises(ValueError):phase_panels([row,row],1)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/nonoverlap_rate_diagnostic/development.json').read_text())
        actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.nonoverlap_rate_diagnostic','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
