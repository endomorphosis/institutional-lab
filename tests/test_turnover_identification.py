from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.turnover_identification import identify_turnover
from empirical.v24.turnover_identification import evaluate
from empirical.v22.evaluate import ROOT

class TurnoverTests(unittest.TestCase):
    def test_exhaustive_aggregate_oracle(self):
        tables={}
        for assigned in itertools.combinations_with_replacement(range(9),4):
            flat=[assigned.count(k) for k in range(9)]
            p=tuple(sum(flat[3*i:3*i+3]) for i in range(3));q=tuple(sum(flat[j::3]) for j in range(3))
            tables.setdefault((p,q),[]).append(sum(flat[k] for k in range(9) if k not in (0,4,8)))
        for (p,q),moves in tables.items():
            result=identify_turnover(tuple(F(v,4) for v in p),tuple(F(v,4) for v in q))
            self.assertEqual(F(result['state_change_lower']),F(min(moves),4));self.assertEqual(F(result['state_change_upper']),F(max(moves),4))
            for side,values in result['witnesses'].items():
                joint=[[F(v) for v in row] for row in values]
                self.assertTrue(all(v>=0 for row in joint for v in row))
                self.assertEqual([sum(row) for row in joint],[F(v,4) for v in p])
                self.assertEqual([sum(row[j] for row in joint) for j in range(3)],[F(v,4) for v in q])
                self.assertEqual(sum(joint[i][j] for i in range(3) for j in range(3) if i!=j),F(result['state_change_'+side]))

    def test_known_cases_and_guards(self):
        r=identify_turnover((F(1,3),)*3,(F(1,3),)*3)
        self.assertEqual(r['state_change_lower'],'0');self.assertEqual(r['state_change_upper'],'1')
        # Summing the six off-diagonal cell maxima gives 2, an impossible mass.
        r=identify_turnover((F(4,5),F(1,10),F(1,10)),(F(4,5),F(1,10),F(1,10)))
        self.assertEqual(r['state_change_upper'],'2/5')
        self.assertEqual(identify_turnover((1,0,0),(0,1,0))['state_change_lower'],'1')
        for bad in ((True,0,0),(.5,.5,0),(1,1,1),(-1,1,1),(F(1,2**129),0,1-F(1,2**129))):
            with self.assertRaises(ValueError):identify_turnover(bad,(1,0,0))
            with self.assertRaises(ValueError):identify_turnover((1,0,0),bad)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/turnover_identification/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        self.assertEqual(len(actual['endpoints']),24)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.turnover_identification','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
