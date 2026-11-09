from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.stock_flow_identification import identify_stock_flows
from empirical.v24.stock_flow_identification import evaluate
from empirical.v22.evaluate import ROOT

class StockFlowTests(unittest.TestCase):
    def test_exhaustive_integer_transport_oracle(self):
        # Enumerate every 3-person assignment to nine joint cells, independently
        # group by margins, then check every sharp bound and feasible witness.
        tables={}
        for assigned in itertools.combinations_with_replacement(range(9),3):
            flat=[assigned.count(k) for k in range(9)]
            p=tuple(sum(flat[3*i:3*i+3]) for i in range(3));q=tuple(sum(flat[j::3]) for j in range(3))
            tables.setdefault((p,q),[]).append(flat)
        for (p,q),feasible in tables.items():
            result=identify_stock_flows(tuple(F(v,3) for v in p),tuple(F(v,3) for v in q))
            for k,cell in enumerate(result['cells']):
                i,j=divmod(k,3)
                self.assertEqual(F(cell['joint_lower']),F(min(t[k] for t in feasible),3))
                self.assertEqual(F(cell['joint_upper']),F(max(t[k] for t in feasible),3))
                for label,w in cell['witnesses'].items():
                    joint=[[F(v) for v in row] for row in w['joint']]
                    self.assertEqual([sum(row) for row in joint],[F(v,3) for v in p])
                    self.assertEqual([sum(row[b] for row in joint) for b in range(3)],[F(v,3) for v in q])
                    self.assertEqual(joint[i][j],F(cell['joint_'+label]))
                    self.assertTrue(all(v>=0 for row in joint for v in row))
                    for a,row in enumerate(w['transition_rows']):
                        if not p[a]:self.assertIsNone(row)
                        else:self.assertEqual([F(v)*F(p[a],3) for v in row],joint[a])

    def test_nonidentification_and_guards(self):
        p=(F(1,2),F(1,4),F(1,4));result=identify_stock_flows(p,p)
        ee=result['cells'][0]
        self.assertEqual(ee['joint_lower'],'0');self.assertEqual(ee['joint_upper'],'1/2')
        self.assertNotEqual(ee['witnesses']['lower']['joint'],ee['witnesses']['upper']['joint'])
        for bad in ((True,0,0),(.5,.5,0),(1,1,1),(-1,1,1),(F(1,2**129),0,1-F(1,2**129))):
            with self.assertRaises(ValueError):identify_stock_flows(bad,p)
            with self.assertRaises(ValueError):identify_stock_flows(p,bad)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/stock_flow_identification/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        self.assertEqual(len(actual['endpoints']),24)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.stock_flow_identification','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
