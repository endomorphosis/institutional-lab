from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.duration_labor import duration_labor
from institutional_lab.labor_spell_diagnostic import spell_diagnostic
from empirical.v24.duration_labor import evaluate,tilt_later_hazards
from empirical.v22.evaluate import ROOT

class DurationLaborTests(unittest.TestCase):
    def test_independent_paths_and_age_reset(self):
        first=((F(1,2),F(1,4),F(1,4)),(F(1,3),F(1,3),F(1,3)),(0,F(1,2),F(1,2)))
        later=tilt_later_hazards(first,F(2));matrices=(first,)+(later,)*11
        for origin in range(3):
            h=4;r=duration_labor('EUN'[origin],matrices,h);joint={};occupancy=[F(0)]*3;survival=F(0)
            for tail in itertools.product(range(3),repeat=h):
                path=(origin,)+tail;age=1;mass=F(1)
                for a,b in zip(path,path[1:]):
                    mass*=matrices[age-1][a][b];age=age+1 if a==b else 1
                joint[(path[-1],age)]=joint.get((path[-1],age),F(0))+mass
                for s in range(3):occupancy[s]+=mass*sum(v==s for v in path[:-1])
                if all(s==origin for s in path):survival+=mass
            actual={( 'EUN'.index(x['state']),x['consecutive_periods']):F(x['mass']) for x in r['history'][-1]['state_age_mass']}
            self.assertEqual(actual,{k:v for k,v in joint.items() if v})
            self.assertEqual(list(map(F,r['expected_state_periods'])),occupancy)
            self.assertEqual(F(r['history'][-1]['uninterrupted_initial_state']),survival)

    def test_homogeneous_reduction_boundaries_guards(self):
        m=((F(1,2),F(1,2),0),(0,F(1,2),F(1,2)),(F(1,2),0,F(1,2)))
        for state in 'EUN':
            d=duration_labor(state,(m,)*12,12);old=spell_diagnostic(m,state,12)
            self.assertEqual(d['endpoint_shares'],old['endpoint_distribution'])
            self.assertEqual(d['expected_state_periods']['EUN'.index(state)],old['expected_initial_state_periods'])
            self.assertEqual(d['history'][-1]['uninterrupted_initial_state'],old['no_first_exit_by_horizon'])
        self.assertEqual(duration_labor('U',(m,)*12,0)['endpoint_shares'],['0','1','0'])
        identity=((1,0,0),(0,1,0),(0,0,1));self.assertEqual(tilt_later_hazards(identity,F(2)),identity)
        deterministic=((0,1,0),(0,0,1),(1,0,0));self.assertEqual(tilt_later_hazards(deterministic,F(1,2)),deterministic)
        for state,matrices,h in (('X',(m,)*12,1),('E',(m,)*11,1),('E',(m,)*12,True),('E',(m,)*12,13),('E',(((1,1,1),)*3,)*12,1)):
            with self.assertRaises(ValueError):duration_labor(state,matrices,h)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/duration_labor/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        firsts=[c['states']['U']['history'][0]['state_shares'] for c in actual['cases'].values()];self.assertTrue(all(x==firsts[0] for x in firsts))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.duration_labor','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
