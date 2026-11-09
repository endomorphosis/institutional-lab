from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.blend_horizon_diagnostic import propagate_blend,evaluate
from empirical.v24.online_transition_blend import evaluate as blend
from empirical.v24.rolling_share_forecast import evaluate as rolling
from empirical.v22.evaluate import ROOT

class BlendHorizonTests(unittest.TestCase):
    def test_path_enumeration_and_guards(self):
        p=(F(1,2),F(1,3),F(1,6));m=((F(1,2),F(1,2),0),(0,F(1,3),F(2,3)),(F(1,4),0,F(3,4)))
        for h in range(5):
            expected=[F(0)]*3
            for path in itertools.product(range(3),repeat=h+1):
                mass=p[path[0]]
                for a,b in zip(path,path[1:]):mass*=m[a][b]
                expected[path[-1]]+=mass
            self.assertEqual(propagate_blend(p,m,h),tuple(expected))
        for h in (True,-1,13,1.0):
            with self.assertRaises(ValueError):propagate_blend(p,m,h)
        for matrix in ((m[0],),((1,1,1),)*3,((True,0,0),)*3):
            with self.assertRaises(ValueError):propagate_blend(p,matrix,1)
        tiny=F(1,2**64);derived=((1-tiny,tiny,0),(0,1,0),(0,0,1))
        self.assertEqual(propagate_blend((1,0,0),derived,1),(1-tiny,tiny,0))
        with self.assertRaises(ValueError):propagate_blend((1,0,0),((1-F(1,2**129),F(1,2**129),0),(0,1,0),(0,0,1)),1)

    def test_matrix_power_and_one_step_reconciliation(self):
        path=ROOT/'sources/monthly.csv';result=evaluate(path);learned={r['origin_month']:r for r in blend(path)['endpoints']};origins={r['origin_month']:r for r in rolling(path)['origins']}
        def multiply(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        for h,group in result['by_horizon'].items():
            for r in group['endpoints']:
                b=learned[r['origin_month']];matrix=[[F(v) for v in row] for row in b['transition_matrix']]
                power=[[F(i==j) for j in range(3)] for i in range(3)]
                for _ in range(int(h)):power=multiply(power,matrix)
                p=list(map(F,origins[r['origin_month']]['initial_shares']))
                oracle=[sum(p[i]*power[i][j] for i in range(3)) for j in range(3)]
                self.assertEqual(list(map(F,r['blend_forecast_shares'])),oracle)
                self.assertEqual(r['lagged_weight'],b['lagged_weight']);self.assertEqual(r['training_pairs'],b['training_pairs'])
                if h=='1':self.assertEqual(r['total_variation'],b['stock_total_variation'])
            common=result['common_origin_subset'][h]
            self.assertEqual(common['origin_count'],13)
            subset=[r for r in group['endpoints'] if r['origin_month'] in common['origins']]
            for m,value in common['mean_total_variation'].items():self.assertEqual(F(value),sum(F(r['total_variation'][m]) for r in subset)/13)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/blend_horizon_diagnostic/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.blend_horizon_diagnostic','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
