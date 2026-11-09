from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.forecast_error_transport import decompose_forecast_error
from empirical.v24.forecast_error_transport import evaluate
from empirical.v22.evaluate import ROOT

class ErrorTransportTests(unittest.TestCase):
    def test_cancellation_zero_and_guards(self):
        identity=((1,0,0),(0,1,0),(0,0,1));p=(F(1,2),F(1,2),0)
        r=decompose_forecast_error([p,(1,0,0),p],identity)
        self.assertEqual(r['endpoint_total_variation'],'0');self.assertEqual(r['sum_transported_half_l1'],'1');self.assertEqual(r['cancellation_gap'],'1')
        r=decompose_forecast_error([p],identity);self.assertEqual(r['steps'],[]);self.assertEqual(r['endpoint_signed_error'],['0','0','0'])
        for path,m in (([],identity),([p]*14,identity),([(.5,.5,0)],identity),([p],((1,1,1),)*3)):
            with self.assertRaises(ValueError):decompose_forecast_error(path,m)

    def test_independent_matrix_power_oracle(self):
        matrix=((F(1,2),F(1,4),F(1,4)),(0,F(2,3),F(1,3)),(F(1,3),0,F(2,3)))
        path=[(F(i,24),F(12-i,24),F(1,2)) for i in range(13)]
        r=decompose_forecast_error(path,matrix)
        def multiply(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        for t,row in enumerate(r['steps'],1):
            power=[[F(i==j) for j in range(3)] for i in range(3)]
            for _ in range(12-t):power=multiply(power,matrix)
            error=[path[t][j]-sum(path[t-1][i]*matrix[i][j] for i in range(3)) for j in range(3)]
            oracle=[sum(error[i]*power[i][j] for i in range(3)) for j in range(3)]
            self.assertEqual(list(map(F,row['one_step_residual'])),error)
            self.assertEqual(list(map(F,row['transported_to_endpoint'])),oracle)
            self.assertEqual(sum(oracle),0)
            self.assertLessEqual(F(row['transported_half_l1']),F(row['residual_half_l1']))
        for j in range(3):self.assertEqual(sum(F(s['transported_to_endpoint'][j]) for s in r['steps']),F(r['endpoint_signed_error'][j]))

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/forecast_error_transport/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        self.assertEqual(len(actual['endpoints']),13);self.assertFalse(actual['forecast_valid'])
        for r in actual['endpoints']:
            d=r['decomposition'];self.assertEqual(F(d['sum_transported_half_l1'])-F(d['endpoint_total_variation']),F(d['cancellation_gap']))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.forecast_error_transport','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
