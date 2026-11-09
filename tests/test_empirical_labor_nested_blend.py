from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.empirical_labor_blend import ALPHAS,blend_matrix,select_alpha
from institutional_lab.empirical_labor import IDENTITY
from empirical.v22.nested_blend_evaluate import evaluate
from empirical.v22.evaluate import ROOT,load_rows

class BlendTests(unittest.TestCase):
    def test_limits_ties_guards(self):
        matrix=((.5,.25,.25),(.1,.8,.1),(.2,.3,.5))
        self.assertEqual(blend_matrix(matrix,0),IDENTITY);self.assertEqual(blend_matrix(matrix,1),matrix)
        self.assertEqual(blend_matrix(matrix,.5)[0],(.75,.125,.125))
        self.assertEqual(select_alpha([1]*5)['exactly_tied_alphas'],list(ALPHAS))
        self.assertEqual(select_alpha([3,1,1,2,3])['selected_alpha'],.25)
        for value in (True,float('nan'),.3,'0'):
            with self.assertRaises(ValueError):blend_matrix(matrix,value)
        for scores in ([1]*4,[True]*5,[float('inf')]*5,[-1]*5):
            with self.assertRaises(ValueError):select_alpha(scores)
        with self.assertRaises(ValueError):blend_matrix(((1,1,1),)*3,.5)

    def test_independent_candidate_score_reconstruction_and_calendar(self):
        rows=load_rows(ROOT/'sources/monthly.csv');before=deepcopy(rows);report=evaluate(rows)
        first=report['selections']['2022-12']['inner_origins']
        self.assertEqual([r['inner_origin'] for r in first],['2022-06','2022-07','2022-08','2022-09','2022-10','2022-11'])
        for month,selection in report['selections'].items():
            scores=[]
            for alpha in ALPHAS:
                individual=[]
                for inner in selection['inner_origins']:
                    self.assertLess(inner['inner_origin'],inner['target_month']);self.assertLessEqual(inner['target_month'],month)
                    self.assertEqual(inner['training_end'],inner['inner_origin']);self.assertGreaterEqual(inner['training_month_count'],6)
                    x=inner['initial_stocks_thousands'];p=inner['adaptive_matrix'];observed=inner['observed_target_stocks_thousands']
                    prediction=[(1-alpha)*x[j]+alpha*sum(x[i]*p[i][j] for i in range(3)) for j in range(3)]
                    score=sum(abs(a-b) for a,b in zip(prediction,observed))/3
                    stored=next(c for c in inner['candidates'] if c['alpha']==alpha)
                    self.assertAlmostEqual(score,stored['stock_mae'],places=7);individual.append(score)
                scores.append(sum(individual)/6)
            for a,b in zip(scores,selection['candidate_scores']):self.assertAlmostEqual(a,b['mean_stock_mae'],places=7)
            self.assertEqual(selection['selected_alpha'],ALPHAS[min(range(5),key=lambda i:(scores[i],i))])
        self.assertEqual(report['selected_alpha_counts'],{'0.0':13,'0.25':3,'0.5':1,'0.75':0,'1.0':7})
        for h,count in ((1,24),(3,22),(6,19),(12,13)):
            self.assertEqual(report['by_horizon'][str(h)]['origin_count'],count)
            self.assertEqual(report['common_origin_subset'][str(h)]['origin_count'],13)
        self.assertEqual(rows,before)

    def test_inner_and_outer_no_leakage(self):
        rows=load_rows(ROOT/'sources/monthly.csv');original=evaluate(rows)
        for cutoff in ('2022-06','2022-12','2023-06','2024-06'):
            changed=deepcopy(rows)
            for row in changed:
                if row['month']>cutoff:
                    for key in row:
                        if key!='month':row[key]*=1.01
            result=evaluate(changed)
            for month,selection in original['selections'].items():
                other=result['selections'][month]
                if month<=cutoff:self.assertEqual(selection,other)
                for a,b in zip(selection['inner_origins'],other['inner_origins']):
                    if a['inner_origin']<=cutoff:
                        self.assertEqual(a['adaptive_matrix'],b['adaptive_matrix'])
                        for x,y in zip(a['candidates'],b['candidates']):self.assertEqual(x['predicted_stocks_thousands'],y['predicted_stocks_thousands'])
            for h,section in original['by_horizon'].items():
                for a,b in zip(section['endpoints'],result['by_horizon'][h]['endpoints']):
                    if a['origin_month']<=cutoff:self.assertEqual(a['predicted_stocks_thousands'],b['predicted_stocks_thousands'])

    def test_report_cli_and_malformed(self):
        rows=load_rows(ROOT/'sources/monthly.csv');report=evaluate(rows)
        retained=json.loads(Path('validation/empirical_labor_nested_blend/development.json').read_text())
        for k,v in json.loads(json.dumps(report)).items():self.assertEqual(retained[k],v)
        for data in (None,rows[:-1],[{}]*len(rows)):
            with self.assertRaises(ValueError):evaluate(data)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json';cmd=[sys.executable,'-m','empirical.v22.nested_blend_evaluate','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-blend.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())

if __name__=='__main__':unittest.main()
