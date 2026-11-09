import copy
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.source_margin_cohort import hamilton,construct_cohorts
from empirical.v24.source_margin_cohort import source_cohorts,assessment
from empirical.v22.evaluate import ROOT

class SourceMarginTests(unittest.TestCase):
    def test_hamilton_exact_ties_and_bounds(self):
        self.assertEqual(hamilton((F(1,3),)*3,2),(1,1,0))
        self.assertEqual(hamilton((F(1,3),)*3,1),(1,0,0))
        self.assertEqual(hamilton((0,0,1),100),(0,0,100))
        self.assertEqual(hamilton((F(1,3),)*3,0),(0,0,0))
        for a in range(6):
            for b in range(6-a):
                shares=(F(a,5),F(b,5),F(5-a-b,5))
                for n in range(11):
                    counts=hamilton(shares,n);self.assertEqual(sum(counts),n)
                    for p,c in zip(shares,counts):self.assertLessEqual(abs(c-n*p),1)
        for shares,n in (((True,0,0),3),((F(1,2),)*3,3),((1,0,0),True),((1,0,0),101),((F(1,2**129),0,1-F(1,2**129)),2)):
            with self.assertRaises(ValueError):hamilton(shares,n)

    def test_ownership_margins_and_fixed_priority(self):
        for stocks in ((1,1,1),(100,0,0),(0,0,100),(3,2,5),(6,1,4)):
            for n in (2,6,10,100):
                original=copy.deepcopy(stocks);result=construct_cohorts(stocks,n=n);self.assertEqual(stocks,original)
                a=result['cases']['balanced'];b=result['cases']['assortative']
                self.assertEqual([{k:v for k,v in r.items() if k!='owner'} for r in a['residents']],[{k:v for k,v in r.items() if k!='owner'} for r in b['residents']])
                for case in (a,b):
                    table=case['owner_by_state_counts'];self.assertEqual([sum(row) for row in table],[n//2,n//2]);self.assertEqual([sum(row[i] for row in table) for i in range(3)],result['integer_state_counts'])
                    self.assertEqual(len({r['id'] for r in case['residents']}),n);self.assertEqual([r['priority'] for r in case['residents']],list(range(n)))
                for i in range(3):self.assertLessEqual(abs(a['owner_by_state_counts'][0][i]-a['owner_by_state_counts'][1][i]),1)
                self.assertEqual(result,construct_cohorts(stocks,n=n))
        for stocks,n in (((0,0,0),100),((-1,2,3),100),((1,2,3),3),((1,2,3),True),((1.,2,3),100)):
            with self.assertRaises(ValueError):construct_cohorts(stocks,n=n)

    def test_source_no_future_influence_and_guards(self):
        path=ROOT/'sources/monthly.csv';baseline=assessment(path)
        self.assertEqual(baseline['construction']['integer_state_counts'],[60,2,38])
        self.assertEqual(baseline['construction']['cases']['balanced']['owner_by_state_counts'],[[30,1,19],[30,1,19]])
        with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        def write(target,data):
            with target.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(data)
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'data.csv';future=copy.deepcopy(rows)
            for row in future:
                if row['month'].startswith('2024'):
                    for key in fields[1:]:row[key]=str(F(row[key])+17)
            write(target,future);self.assertEqual(assessment(target),baseline)
            malformed=copy.deepcopy(rows)
            for row in malformed:
                if row['month']=='2023-12':row['U']='1e-1000000000'
            write(target,malformed)
            with self.assertRaises(ValueError):source_cohorts(target)
            write(target,rows[:-1])
            with self.assertRaises(ValueError):source_cohorts(target)

    def test_retained_cli(self):
        saved=json.loads(Path('validation/source_margin_cohort/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.source_margin_cohort','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
