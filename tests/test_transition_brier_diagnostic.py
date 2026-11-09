import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.transition_brier_diagnostic import brier_decomposition,evaluate
from empirical.v22.evaluate import ROOT

class TransitionBrierTests(unittest.TestCase):
    def test_expected_outcome_oracle(self):
        for p,q in (((1,0,0),(0,1,0)),((F(1,3),)*3,(F(1,3),)*3),((F(1,2),F(1,3),F(1,6)),(F(1,4),F(1,4),F(1,2)))):
            r=brier_decomposition(p,q)
            oracle=sum(q[k]*sum((p[j]-int(j==k))**2 for j in range(3)) for k in range(3))
            self.assertEqual(r['expected_brier'],oracle)
            self.assertEqual(r['expected_brier'],r['observed_distribution_term']+r['excess_brier'])
            self.assertGreaterEqual(r['excess_brier'],0)
        self.assertEqual(brier_decomposition((1,0,0),(0,1,0))['expected_brier'],2)
        for bad in ((True,0,0),(.5,.5,0),(1,1,1),(-1,1,1)):
            with self.assertRaises(ValueError):brier_decomposition(bad,(1,0,0))

    def test_raw_source_origin_only_oracle(self):
        with (ROOT/'sources/monthly.csv').open(newline='') as stream:rows=list(csv.DictReader(stream))
        result=evaluate(ROOT/'sources/monthly.csv');by_month={r['month']:i for i,r in enumerate(rows)}
        for r in result['endpoints']:
            i=by_month[r['origin_month']];target=rows[i+1]
            self.assertEqual(target['month'],r['target_month'])
            actual=[[F(target[a+b])/sum(F(target[a+c]) for c in 'EUN') for b in 'EUN'] for a in 'EUN']
            self.assertEqual([[F(v) for v in row] for row in r['observed_transition_rows']],actual)
            for name,model in r['models'].items():
                training=rows[1:i+1] if name=='expanding_pooled' else [rows[i]]
                matrix=[[sum(F(t[a+b]) for t in training)/sum(F(t[a+c]) for t in training for c in 'EUN') for b in 'EUN'] for a in 'EUN']
                if name=='persistence':matrix=[[F(a==b) for b in range(3)] for a in range(3)]
                expected=[]
                for a,state in enumerate('EUN'):
                    score=sum(actual[a][k]*sum((matrix[a][j]-int(j==k))**2 for j in range(3)) for k in range(3));expected.append(score)
                    self.assertEqual(F(model['by_state'][state]['expected_brier']),score)
                weights=[F(rows[i][s])/sum(F(rows[i][t]) for t in 'EUN') for s in 'EUN']
                self.assertEqual(F(model['equal_row_mean']['expected_brier']),sum(expected)/3)
                self.assertEqual(F(model['origin_stock_weighted_mean']['expected_brier']),sum(w*e for w,e in zip(weights,expected)))
        for weighting,models in result['summary'].items():
            for name,scores in models.items():
                for key,value in scores.items():self.assertEqual(F(value),sum(F(r['models'][name][weighting][key]) for r in result['endpoints'])/24)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/transition_brier_diagnostic/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.transition_brier_diagnostic','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
