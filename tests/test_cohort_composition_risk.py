import copy
import csv
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.cohort_composition_risk import composition_moments
from empirical.v24.cohort_composition_risk import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,3),0,F(2,3)),(0,F(1,4),F(3,4)))
S=(F(1,2),F(1,3),F(1,6))
I=((1,0,0),(0,1,0),(0,0,1))

class CompositionRiskTests(unittest.TestCase):
    def test_independent_unmerged_path_oracle(self):
        result=composition_moments((1,1,0),S,P,2)
        for mode in ('fixed_counts','iid_source_initialization'):
            weights=[]
            for a,b in product(product(range(3),repeat=3),repeat=2):
                prob=(F(a[0]==0 and b[0]==1) if mode=='fixed_counts' else S[a[0]]*S[b[0]])
                for path in (a,b):
                    for start,end in zip(path,path[1:]):prob*=P[start][end]
                counts=tuple(int(a[-1]==i)+int(b[-1]==i) for i in range(3));weights.append((prob,counts))
            self.assertEqual(sum(w for w,_ in weights),1)
            mean=[sum((w*c[i] for w,c in weights),F(0)) for i in range(3)]
            cov=[[sum((w*(c[i]-mean[i])*(c[j]-mean[j]) for w,c in weights),F(0)) for j in range(3)] for i in range(3)]
            self.assertEqual(list(map(F,result[mode]['expected_counts'])),mean)
            self.assertEqual([[F(v) for v in row] for row in result[mode]['count_covariance']],cov)
            self.assertEqual([[F(v) for v in row] for row in result[mode]['share_covariance']],[[v/4 for v in row] for row in cov])
        law=result['law_total_covariance'];self.assertEqual(law['reconciliation_residual'],[['0']*3]*3)

    def test_edges_rounding_distinction_and_guards(self):
        original=copy.deepcopy((P,S));zero=composition_moments((1,1,0),S,P,0)
        self.assertEqual(zero['fixed_counts']['count_covariance'],[['0']*3]*3)
        identity=composition_moments((1,1,0),S,I,12);self.assertEqual(identity['fixed_counts'],zero['fixed_counts'])
        deterministic=composition_moments((1,1,0),(1,0,0),((0,1,0),(0,1,0),(0,1,0)),3)
        self.assertEqual(deterministic['iid_source_initialization']['count_covariance'],[['0']*3]*3)
        difference=composition_moments((0,2,0),(1,0,0),((1,0,0),(F(1,2),F(1,2),0),(0,0,1)),1)
        self.assertLess(F(difference['iid_source_initialization']['count_covariance'][0][0])-F(difference['fixed_counts']['count_covariance'][0][0]),0)
        matched=composition_moments((1,1,0),(F(1,2),F(1,2),0),P,3)
        self.assertEqual(matched['fixed_vs_source']['fixed_minus_expected_conditional_count_covariance'],[['0']*3]*3)
        self.assertEqual((P,S),original)
        for counts in ((0,0,0),(True,1,0),(-1,2,0),(101,0,0),(1.,1,0)):
            with self.assertRaises(ValueError):composition_moments(counts,S,P,1)
        for horizon in (True,-1,13):
            with self.assertRaises(ValueError):composition_moments((1,1,0),S,P,horizon)
        with self.assertRaises(ValueError):composition_moments((1,1,0),(True,0,0),P,1)
        with patch('institutional_lab.cohort_composition_risk.RESULT_BITS',1):
            with self.assertRaises(ValueError):composition_moments((1,1,0),S,P,2)

    def test_source_no_leakage_report_and_cli(self):
        path=ROOT/'sources/monthly.csv';result=assessment(path);saved=json.loads(Path('validation/cohort_composition_risk/assessment.json').read_text())
        for key in result:self.assertEqual(result[key],saved[key])
        with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        for row in rows:
            if row['month'].startswith('2024'):
                for key in fields[1:]:row[key]=str(F(row[key])+7)
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'source.csv'
            with target.open('w',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            self.assertEqual(assessment(target),result)
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.cohort_composition_risk','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
