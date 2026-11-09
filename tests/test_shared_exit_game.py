from copy import deepcopy
from fractions import Fraction as F
from itertools import product,permutations,combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.shared_exit_game import evaluate_shared_exit
from empirical.v24.shared_exit_game import assessment
from empirical.v22.evaluate import ROOT


def resident(label,owner,value,priority,h=False,d=True,affordable=True):
    return dict(id=label,owner=owner,owner_pv=value,priority=priority,demand_H=h,demand_D=d,affordable=affordable)

class SharedExitTests(unittest.TestCase):
    def test_independent_subset_allocation_payoffs_and_nash(self):
        people=[resident('a',0,3,2,h=True),resident('b',1,5,0),resident('c',0,7,1,affordable=False),resident('d',1,2,3)]
        original=deepcopy(people)
        for capacity in range(5):
            report=evaluate_shared_exit(people,capacity=capacity,extraction_gains=(4,2))
            reference={}
            for actions in product('HD',repeat=2):
                eligible=[p for p in people if p['affordable'] and p['demand_'+actions[p['owner']]]]
                size=min(capacity,len(eligible))
                subsets=list(combinations(eligible,size))
                chosen=min(subsets,key=lambda group:sorted(p['priority'] for p in group))
                loss=[sum(p['owner_pv'] for p in chosen if p['owner']==owner) for owner in (0,1)]
                payoff=[sum(p['owner_pv'] for p in people if p['owner']==owner)-loss[owner]+((4,2)[owner] if actions[owner]=='D' else 0) for owner in (0,1)]
                key=''.join(actions);reference[key]=payoff;outcome=report['outcomes'][key]
                self.assertEqual(set(outcome['departing_ids']),{p['id'] for p in chosen})
                self.assertEqual(list(map(F,outcome['owner_payoffs'])),payoff)
                self.assertLessEqual(sum(outcome['departures_by_owner']),capacity)
                self.assertEqual(len(outcome['departing_ids']),len(set(outcome['departing_ids'])))
            expected=[]
            for profile,payoff in reference.items():
                alternatives=[('D' if profile[0]=='H' else 'H')+profile[1],profile[0]+('D' if profile[1]=='H' else 'H')]
                gains=[reference[alternatives[i]][i]-payoff[i] for i in (0,1)]
                self.assertEqual(list(map(F,report['outcomes'][profile]['unilateral_switch_payoff_gains'])),gains)
                if max(gains)<=0:expected.append(profile)
            self.assertEqual(report['pure_nash_profiles'],expected)
        for order in permutations(people):self.assertEqual(evaluate_shared_exit(list(order),capacity=1,extraction_gains=(4,2)),evaluate_shared_exit(people,capacity=1,extraction_gains=(4,2)))
        self.assertEqual(people,original)

    def test_spillover_ties_and_baseline(self):
        people=[resident('a',0,3,0),resident('b',1,5,1)]
        shared=evaluate_shared_exit(people,capacity=1,extraction_gains=(4,4))
        ample=evaluate_shared_exit(people,capacity=2,extraction_gains=(4,4))
        self.assertEqual(shared['pure_nash_profiles'],['DD']);self.assertEqual(ample['pure_nash_profiles'],['DH'])
        self.assertEqual(shared['outcomes']['HD']['departing_ids'],['b']);self.assertEqual(shared['outcomes']['DD']['departing_ids'],['a'])
        ties=evaluate_shared_exit(people,capacity=0,extraction_gains=(0,0))
        self.assertEqual(ties['pure_nash_profiles'],['HH','HD','DH','DD'])
        people[0]['affordable']=False
        self.assertEqual(evaluate_shared_exit(people,capacity=2,extraction_gains=(4,4))['baseline_owner_pv'],['3','5'])

    def test_invalid_bounds(self):
        people=[resident('a',0,3,0),resident('b',1,5,1)]
        for capacity in (True,-1,13,1.0):
            with self.assertRaises(ValueError):evaluate_shared_exit(people,capacity=capacity,extraction_gains=(4,4))
        for key,value in (('owner',True),('owner',2),('priority',0),('id','a'),('owner_pv',float('nan')),('owner_pv',True),('owner_pv',-1),('owner_pv',F(1,2**2049)),('affordable',1),('demand_D',False)):
            changed=deepcopy(people);changed[1][key]=value
            if key=='demand_D':changed[1]['demand_H']=True
            with self.assertRaises(ValueError):evaluate_shared_exit(changed,capacity=1,extraction_gains=(4,4))
        with self.assertRaises(ValueError):evaluate_shared_exit(people*7,capacity=1,extraction_gains=(4,4))
        for gain in (True,1.0,-1,F(1,2**2049)):
            with self.assertRaises(ValueError):evaluate_shared_exit(people,capacity=1,extraction_gains=(gain,4))

    def test_aggregate_result_budget(self):
        # Coprime Mersenne denominators: inputs fit, their sum exceeds result cap.
        exponents=(1993,1997,1999,2003,2011,2017,2027)
        people=[resident('r'+str(i),0,F(1,2**p-1),i) for i,p in enumerate(exponents)]
        people.append(resident('other',1,1,7))
        with self.assertRaisesRegex(ValueError,'baseline exceeds exact bit budget'):
            evaluate_shared_exit(people,capacity=1,extraction_gains=(1,1))

    def test_runner_reproduction_and_guards(self):
        report=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/shared_exit_game/stress_assessment.json').read_text())
        for k,v in report.items():self.assertEqual(retained[k],v)
        self.assertEqual(report['scenarios']['one_shared_slot']['pure_nash_profiles'],['DD'])
        self.assertNotIn('capacity',retained['source_verification'])
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.shared_exit_game','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-shared.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())

if __name__=='__main__':unittest.main()
