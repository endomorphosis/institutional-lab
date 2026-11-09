import copy
from collections import Counter
from fractions import Fraction as F
from itertools import product,combinations
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.cohort_labor_exit import _uniform_indices,simulate_cohort
from institutional_lab.lottery_cohort import simulate_lottery_cohort,lottery_ensemble
from institutional_lab.lottery_labor_exit import admission_fiscal_distribution
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from empirical.v24.lottery_cohort import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,3),F(2,3),0),(0,0,1))
R=[dict(id=f'r{i}',owner=i%2,labor_state='E' if i%2 else 'U',priority=i,affordable=True,demand_H=(i==0),demand_D=True) for i in range(6)]
C=dict(labor_matrix=P,net_rewards=(2,1,0),discount=F(1,2),initial_horizon=2,destination_capacity=2,gains_per_resident=(1,1),ticks=3,epsilon=F(1,10),initial_profile='DD')

class LotteryTests(unittest.TestCase):
    def test_subset_ticket_law(self):
        for m in range(1,6):
            for k in range(m+1):
                draws=[range(m-i) for i in range(k)] if 0<k<m else []
                counts=Counter()
                for tickets in product(*draws):
                    class Ticket:
                        def __init__(self):self.remaining=list(tickets)
                        def randrange(self,n):
                            v=self.remaining.pop(0)
                            if not 0<=v<n:raise AssertionError('bad integer draw')
                            return v
                    counts[tuple(_uniform_indices(Ticket(),m,k))]+=1
                self.assertEqual(set(counts),set(combinations(range(m),k)));self.assertEqual(len(set(counts.values())),1)
        for m,k in ((True,0),(2,True),(101,1),(3,4),(-1,0)):
            with self.assertRaises(ValueError):_uniform_indices(random.Random(1),m,k)

    def test_independent_larger_replay(self):
        values=labor_owner_values(P,(2,1,0),F(1,2),2)['state_owner_pv']
        for seed in range(10):
            result=simulate_lottery_cohort(R,seed=seed,**C);rng=random.Random(seed);remaining=copy.deepcopy(R);profile='DD';occupancy=0;total=[F(0),F(0)]
            def draw(outcomes):
                from math import lcm
                denominator=lcm(*(q.denominator for _,q in outcomes));ticket=rng.randrange(denominator)
                for v,q in outcomes:
                    ticket-=q.numerator*(denominator//q.denominator)
                    if ticket<0:return v
            for t,row in enumerate(result['history']):
                free=2-occupancy;pay={};eligible={}
                for policy in ('HH','HD','DH','DD'):
                    eligible[policy]=[r for r in remaining if r['affordable'] and r['demand_'+policy[r['owner']]]]
                    subsets=list(combinations(eligible[policy],min(free,len(eligible[policy]))))
                    # Independent exhaustive expected utility, not inclusion formula.
                    pay[policy]=[sum((sum((values['EUN'.index(r['labor_state'])] for r in remaining if r['owner']==owner and r not in selected),F(0)) for selected in subsets),F(0))/len(subsets)+(sum(r['owner']==owner for r in remaining) if policy[owner]=='D' else 0) for owner in (0,1)]
                    self.assertEqual(list(map(F,row['counterfactual_payoffs'][policy])),pay[policy])
                probabilities={p:F(0) for p in ('HH','HD','DH','DD')}
                for owner in (0,1):
                    options=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];u=[pay[p][owner] for p in options]
                    for p,v in zip(options,u):probabilities[p]+=(F(1,20)+(F(9,10)/u.count(max(u)) if v==max(u) else 0))/2
                profile=draw([(p,q) for p,q in probabilities.items() if q]);candidates=eligible[profile];k=min(free,len(candidates))
                # Equivalent ordered draw without replacement; list swaps preserve ticket mapping.
                order=list(range(len(candidates)))
                if 0<k<len(candidates):
                    for i in range(k):
                        j=i+rng.randrange(len(candidates)-i);order[i],order[j]=order[j],order[i]
                moved=[candidates[i] for i in sorted(order[:k])]
                gains=[F(1,2)**t*sum(r['owner']==i for r in remaining) if profile[i]=='D' else F(0) for i in (0,1)]
                remaining=[r for r in remaining if r not in moved];occupancy+=len(moved)
                for r in remaining:r['labor_state']=draw(list(zip('EUN',map(F,P['EUN'.index(r['labor_state'])]))))
                receipts=[F(1,2)**(t+1)*sum((2,1,0)['EUN'.index(r['labor_state'])] for r in remaining if r['owner']==i) for i in (0,1)]
                self.assertEqual(row['post_residents'],remaining);self.assertEqual(row['new_departure_ids'],[r['id'] for r in moved])
                total=[total[i]+gains[i]+receipts[i] for i in (0,1)]
            self.assertEqual(list(map(F,result['discounted_total'])),total)

    def test_tiny_support_parity_and_guards(self):
        small=R[:2];values=labor_owner_values(P,(2,1,0),F(1,2),2)['state_owner_pv']
        tiny=[dict({k:v for k,v in r.items() if k!='labor_state'},owner_pv=values['EUN'.index(r['labor_state'])]) for r in small]
        oracle=admission_fiscal_distribution(tiny,initial_labor_states={r['id']:r['labor_state'] for r in small},**dict(C,destination_capacity=1,ticks=1))
        support={(tuple(row['labor_states']),row['profile']) for row in oracle['states'] if F(row['probability'])>0}
        for seed in range(20):
            run=simulate_lottery_cohort(small,seed=seed,**dict(C,destination_capacity=1,ticks=1));states={r['id']:r['labor_state'] for r in run['remaining_residents']}
            self.assertIn((tuple(states.get(r['id'],'outside') for r in small),run['terminal_profile']),support)
        for capacity in (0,6):
            a=simulate_cohort(R,seed=7,**dict(C,destination_capacity=capacity));b=simulate_lottery_cohort(R,seed=7,**dict(C,destination_capacity=capacity))
            for key in ('history','discounted_total','departed_residents','remaining_residents'):self.assertEqual(a[key],b[key])
        self.assertEqual(simulate_lottery_cohort(R,seed=7,**C),simulate_lottery_cohort(R[::-1],seed=7,**C))
        with self.assertRaises(ValueError):lottery_ensemble(R,seeds=[1,1],configuration=C)
        with self.assertRaises(ValueError):simulate_lottery_cohort(R,seed=True,**C)

    def test_report(self):
        saved=json.loads(Path('validation/lottery_cohort/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(saved[key],actual[key])
        old=json.loads(Path('validation/cohort_ensemble/stress_assessment.json').read_text())
        self.assertEqual(saved['cases']['priority'],old['cases'])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.lottery_cohort','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
