from fractions import Fraction as F
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from empirical.v24.online_transition_blend import blend_weight,evaluate
from empirical.v24.rolling_share_forecast import evaluate as rolling
from empirical.v24.transition_brier_diagnostic import evaluate as brier
from empirical.v22.evaluate import ROOT

class OnlineBlendTests(unittest.TestCase):
    def test_grid_optimum(self):
        for n,d in ((0,0),(1,0),(-1,2),(5,2),(F(1001,2000),1),(F(7,13),F(9,17))):
            a=blend_weight(n,d)
            if d:
                oracle=min((F(k,1000) for k in range(1001)),key=lambda x:d*x*x-2*n*x)
                self.assertEqual(a,oracle)
            else:self.assertEqual(a,0)
        self.assertEqual(blend_weight(F(1001,2000),1),F(1,2))
        for n,d in ((True,1),(0,.5),(0,-1)):
            with self.assertRaises(ValueError):blend_weight(n,d)

    def test_training_objective_and_future_outcome_isolation(self):
        path=ROOT/'sources/monthly.csv';result=evaluate(path);source=brier(path)
        forecasts={r['origin_month']:r for r in rolling(path)['origins']};terms=[]
        for idx,r in enumerate(result['endpoints']):
            origin=forecasts[r['origin_month']];p=[[F(v) for v in row] for row in origin['matrices']['expanding_pooled']];l=[[F(v) for v in row] for row in origin['matrices']['lagged']]
            q=[[F(v) for v in row] for row in source['endpoints'][idx]['observed_transition_rows']]
            n=sum((t[0] for t in terms[-6:]),F(0));d=sum((t[1] for t in terms[-6:]),F(0))
            self.assertEqual(F(r['training_numerator']),n);self.assertEqual(F(r['training_denominator']),d)
            self.assertEqual(r['training_pair_count'],min(idx,6));self.assertTrue(all(t['target_month']<=r['origin_month'] for t in r['training_pairs']))
            a=F(r['lagged_weight']);self.assertEqual(a,blend_weight(n,d))
            matrix=[[x+a*(y-x) for x,y in zip(pr,lr)] for pr,lr in zip(p,l)]
            self.assertEqual(matrix,[[F(v) for v in row] for row in r['transition_matrix']])
            self.assertEqual(F(r['equal_row_excess_brier']['online_blend']),sum((matrix[i][j]-q[i][j])**2 for i in range(3) for j in range(3))/3)
            terms.append((sum((l[i][j]-p[i][j])*(q[i][j]-p[i][j]) for i in range(3) for j in range(3))/3,sum((l[i][j]-p[i][j])**2 for i in range(3) for j in range(3))/3))
        changed=copy.deepcopy(source)
        for r in changed['endpoints'][10:]:r['observed_transition_rows']=[['1','0','0']]*3
        with patch('empirical.v24.online_transition_blend.brier_evaluate',return_value=changed):altered=evaluate(path)
        for a,b in zip(result['endpoints'][:11],altered['endpoints'][:11]):
            self.assertEqual(a['transition_matrix'],b['transition_matrix']);self.assertEqual(a['lagged_weight'],b['lagged_weight'])

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/online_transition_blend/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.online_transition_blend','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
