from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.labor_spell_diagnostic import spell_diagnostic
from empirical.v24.labor_spell_diagnostic import evaluate
from empirical.v22.evaluate import ROOT

class LaborSpellTests(unittest.TestCase):
    def test_path_enumeration(self):
        m=((F(1,2),F(1,4),F(1,4)),(F(1,3),F(1,3),F(1,3)),(F(1,4),F(1,4),F(1,2)))
        for origin in range(3):
            for h in range(5):
                r=spell_diagnostic(m,'EUN'[origin],h);first=[F(0)]*h;survival=F(0);back=F(0);occupation=F(0);spell=F(0);endpoint=[F(0)]*3
                for tail in itertools.product(range(3),repeat=h):
                    path=(origin,)+tail;mass=F(1)
                    for a,b in zip(path,path[1:]):mass*=m[a][b]
                    exits=[t for t,s in enumerate(path) if s!=origin]
                    if exits:first[exits[0]-1]+=mass
                    else:survival+=mass
                    if exits and path[-1]==origin:back+=mass
                    occupation+=mass*sum(s==origin for s in path[:-1])
                    spell+=mass*min(exits[0] if exits else h,h)
                    endpoint[path[-1]]+=mass
                self.assertEqual(list(map(F,r['endpoint_distribution'])),endpoint)
                self.assertEqual(F(r['no_first_exit_by_horizon']),survival)
                self.assertEqual([F(s['first_exit_probability']) for s in r['steps']],first)
                self.assertEqual(F(r['expected_initial_state_periods']),occupation);self.assertEqual(F(r['restricted_initial_spell_periods']),spell)
                if h:self.assertEqual(F(r['steps'][-1]['left_and_back_at_endpoint']),back)

    def test_cycles_absorbing_and_guards(self):
        cycle=((0,1,0),(1,0,0),(0,0,1));r=spell_diagnostic(cycle,'U',4)
        self.assertEqual(r['no_first_exit_by_horizon'],'0');self.assertEqual(r['steps'][-1]['left_and_back_at_endpoint'],'1')
        self.assertEqual(r['restricted_initial_spell_periods'],'1');self.assertEqual(r['expected_initial_state_periods'],'2')
        r=spell_diagnostic(cycle,'N',12);self.assertEqual(r['no_first_exit_by_horizon'],'1');self.assertEqual(r['restricted_initial_spell_periods'],'12')
        for state,h in (('UU',1),('X',1),(1,1),('U',True),('U',13),('U',-1)):
            with self.assertRaises(ValueError):spell_diagnostic(cycle,state,h)
        with self.assertRaises(ValueError):spell_diagnostic(((F(1,2**33),1-F(1,2**33),0),(0,1,0),(0,0,1)),'E',1)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/labor_spell_diagnostic/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for k in actual:self.assertEqual(actual[k],saved[k])
        for f in actual['fits'].values():
            for d in f['states'].values():
                self.assertEqual(sum(F(r['first_exit_probability']) for r in d['steps'])+F(d['no_first_exit_by_horizon']),1)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.labor_spell_diagnostic','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
