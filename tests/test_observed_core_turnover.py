import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.observed_core_turnover import core_accounting,evaluate
from empirical.v22.evaluate import ROOT

class ObservedCoreTests(unittest.TestCase):
    def test_synthetic_accounting_and_guards(self):
        r=core_accounting((1,0,0,0,2,0,0,0,3))
        self.assertEqual(r['observed_core_state_change_share'],'0')
        r=core_accounting((0,1,0,0,0,1,1,0,0))
        self.assertEqual(r['observed_core_state_change_share'],'1')
        self.assertEqual(r['core_margin_bounds']['state_change_lower'],'0')
        self.assertEqual(r['core_margin_bounds']['state_change_upper'],'1')
        for values in ((0,)*9,(1,)*8,(True,)+(1,)*8,(-1,)+(1,)*8,(.5,)+(1,)*8,(2**129,)+(1,)*8):
            with self.assertRaises(ValueError):core_accounting(values)
        r=core_accounting((0,)*8+(1,))
        self.assertEqual(r['core_origin_shares'],['0','0','1'])
        self.assertEqual(r['core_margin_bounds']['state_change_upper'],'0')

    def test_raw_csv_oracle_and_margin_separation(self):
        with (ROOT/'sources/monthly.csv').open(newline='') as stream:rows={r['month']:r for r in csv.DictReader(stream)}
        result=evaluate(ROOT/'sources/monthly.csv')
        self.assertEqual(len(result['endpoints']),24)
        for record in result['endpoints']:
            current=rows[record['target_month']];prior=rows[record['origin_month']]
            mass=[[F(current[a+b]) for b in 'EUN'] for a in 'EUN'];total=sum(map(sum,mass))
            joint=[[v/total for v in row] for row in mass];p=[sum(row) for row in joint];q=[sum(row[j] for row in joint) for j in range(3)]
            account=record['core'];changed=sum(joint[i][j] for i in range(3) for j in range(3) if i!=j)
            self.assertEqual(F(account['observed_core_state_change_share']),changed)
            self.assertEqual(F(account['core_mass_thousands']),total)
            self.assertEqual([[F(v) for v in row] for row in account['observed_core_joint']],joint)
            self.assertLessEqual(F(account['core_margin_bounds']['state_change_lower']),changed)
            self.assertGreaterEqual(F(account['core_margin_bounds']['state_change_upper']),changed)
            def shares(r):return [F(r[s])/sum(F(r[t]) for t in 'EUN') for s in 'EUN']
            sp,sq=shares(prior),shares(current)
            self.assertEqual(F(record['origin_core_vs_stock_tv']),sum(abs(a-b) for a,b in zip(p,sp))/2)
            self.assertEqual(F(record['destination_core_vs_stock_tv']),sum(abs(a-b) for a,b in zip(q,sq))/2)
            self.assertEqual(record['stock_margin_comparison_valid'],p==sp and q==sq)
        self.assertFalse(any(r['stock_margin_comparison_valid'] for r in result['endpoints']))

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/observed_core_turnover/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.observed_core_turnover','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
