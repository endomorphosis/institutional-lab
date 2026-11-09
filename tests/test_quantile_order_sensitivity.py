from fractions import Fraction as F
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.quantile_order_sensitivity import quantile_order_sensitivity
from institutional_lab.common_shock_moments import survivor_count_moments
from empirical.v24.quantile_order_sensitivity import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,3),F(1,6)),(F(1,3),F(1,6),F(1,2)),(F(1,6),F(1,2),F(1,3)))

class OrderSensitivityTests(unittest.TestCase):
    def test_independent_grid_all_orders(self):
        counts=(2,3,4);result=quantile_order_sensitivity(counts,P)
        self.assertEqual(len(result['cases']),6)
        for order in permutations(range(3)):
            law={}
            for ticket in range(6):
                u=F(2*ticket+1,12);out=[0,0,0]
                for origin in range(3):
                    cumulative=F(0)
                    for dest in order:
                        cumulative+=P[origin][dest]
                        if u<cumulative:out[dest]+=counts[origin];break
                key=tuple(out);law[key]=law.get(key,F(0))+F(1,6)
            case=result['cases'][''.join('EUN'[j] for j in order)]
            self.assertEqual({tuple(r['counts']):F(r['probability']) for r in case['count_distribution']},law)
            mean=[sum(p*x[j] for x,p in law.items()) for j in range(3)]
            covariance=[[sum(p*(x[j]-mean[j])*(x[k]-mean[k]) for x,p in law.items()) for k in range(3)] for j in range(3)]
            self.assertEqual([list(map(F,row)) for row in case['count_covariance']],covariance)
        base=survivor_count_moments(counts,P)
        self.assertEqual(result['cases']['EUN']['count_covariance'],base['common_count_covariance'])
        for j,state in enumerate('EUN'):
            values=[F(c['count_covariance'][j][j]) for c in result['cases'].values()]
            self.assertEqual(F(result['coordinate_variance_ranges'][state]['minimum']),min(values))
            self.assertEqual(F(result['coordinate_variance_ranges'][state]['maximum']),max(values))
        # Nominal category order can change covariance despite identical marginals.
        self.assertGreater(len({json.dumps(c['count_covariance']) for c in result['cases'].values()}),1)

    def test_boundaries_and_guards(self):
        for counts in ((0,0,0),(100,0,0)):
            r=quantile_order_sensitivity(counts,P)
            self.assertEqual(len({json.dumps(c['count_covariance']) for c in r['cases'].values()}),1)
        for counts in ((True,0,0),(-1,1,1),(101,0,0)):
            with self.assertRaises(ValueError):quantile_order_sensitivity(counts,P)
        with self.assertRaises(ValueError):quantile_order_sensitivity((1,1,1),((.5,.5,0),)*3)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/quantile_order_sensitivity/assessment.json').read_text())
        result=assessment(ROOT/'sources/monthly.csv')
        for key in result:self.assertEqual(result[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'result.json';cmd=[sys.executable,'-m','empirical.v24.quantile_order_sensitivity','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
