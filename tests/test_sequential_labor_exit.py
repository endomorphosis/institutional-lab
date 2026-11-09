from fractions import Fraction as F
from itertools import product,combinations
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,tempfile,unittest
from institutional_lab.policy_revision import revision_branches
from institutional_lab.sequential_labor_exit import sweep_fiscal_distribution
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from empirical.v24.sequential_labor_exit import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,2),0,F(1,2)),(0,F(1,2),F(1,2)))
R=(1,3,2);D=F(1,2);V=labor_owner_values(P,R,D,2)['state_owner_pv']
def people():return [dict(id='a',owner=0,owner_pv=V[0],priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=V[1],priority=1,affordable=True,demand_H=False,demand_D=True)]
def subsets(rows,p,free):
    eligible=[r['id'] for r in rows if r['affordable'] and r['demand_'+p[r['owner']]]]
    return list(combinations(eligible,min(free,len(eligible))))
def oracle_choices(table,old,order,noise=F(1,10)):
    result=[]
    for a,b in product('HD',repeat=2):
        profile=old;probability=F(1)
        for owner,action in zip(order,(a,b)):
            profiles=[x+profile[1] if owner==0 else profile[0]+x for x in 'HD']
            values=[table[p][owner] for p in profiles];best=max(values);ties=values.count(best)
            probability*=noise/2+((1-noise)/ties if values['HD'.index(action)]==best else 0)
            profile=action+profile[1] if owner==0 else profile[0]+action
        result.append((profile,probability))
    return result

class SequentialTests(unittest.TestCase):
    def test_order_composition_anti_coordination_symmetry_guards(self):
        table={'HH':(0,0),'HD':(1,1),'DH':(1,1),'DD':(0,0)}
        for old in table:
            laws={}
            for rule,order in (('sequential_01',(0,1)),('sequential_10',(1,0))):
                laws[rule]=dict(revision_branches(table,profile=old,epsilon=F(1,10),revision_rule=rule))
                self.assertEqual(laws[rule],dict(oracle_choices(table,old,order)))
            random=dict(revision_branches(table,profile=old,epsilon=F(1,10),revision_rule='sequential_random_order'))
            self.assertEqual(random,{p:(laws['sequential_01'][p]+laws['sequential_10'][p])/2 for p in table})
            for rule in ('sequential_01','sequential_10','sequential_random_order'):
                self.assertEqual(dict(revision_branches(table,profile=old,epsilon=1,revision_rule=rule)),{p:F(1,4) for p in table})
        random=dict(revision_branches(table,profile='HH',epsilon=F(1,10),revision_rule='sequential_random_order'))
        self.assertEqual(random['HD'],random['DH']);self.assertEqual(random['DD'],F(19,400))
        self.assertNotEqual(random,dict(revision_branches(table,profile='HH',epsilon=F(1,10),revision_rule='synchronous')))
        ties={p:(0,0) for p in table}
        self.assertEqual(dict(revision_branches(ties,profile='HH',epsilon=F(1,10),revision_rule='sequential_random_order')),{p:F(1,4) for p in table})
        with patch('institutional_lab.policy_revision.RESULT_BITS',2):
            with self.assertRaisesRegex(ValueError,'bit budget'):revision_branches(table,profile='HH',epsilon=F(1,10),revision_rule='sequential_random_order')

    def test_independent_full_sweep_admission_labor_flow_paths(self):
        paths=[((0,1),'HH',F(1),(F(0),F(0)))]
        for tick in range(2):
            following=[]
            for codes,old,weight,cash in paths:
                remaining=[dict(r,owner_pv=V[codes[i]]) for i,r in enumerate(people()) if codes[i]!=3];free=1-codes.count(3)
                table={}
                for pair in product('HD',repeat=2):
                    profile=''.join(pair);draws=subsets(remaining,profile,free)
                    table[profile]=tuple(sum(sum((r['owner_pv'] for r in remaining if r['owner']==i and r['id'] not in draw),F(0)) for draw in draws)/len(draws)+(2*sum(r['owner']==i for r in remaining) if profile[i]=='D' else 0) for i in (0,1))
                for order in ((0,1),(1,0)):
                    for profile,choice_probability in oracle_choices(table,old,order):
                        draws=subsets(remaining,profile,free)
                        gain=[D**tick*2*sum(r['owner']==i for r in remaining) if profile[i]=='D' else F(0) for i in (0,1)]
                        for draw in draws:
                            after=tuple(3 if r['id'] in draw else codes[i] for i,r in enumerate(people()))
                            for target in product(range(4),repeat=2):
                                probability=weight*choice_probability/(2*len(draws))
                                for a,b in zip(after,target):probability*=F(b==3) if a==3 else (P[a][b] if b<3 else 0)
                                if probability:
                                    increment=list(gain)
                                    for i,r in enumerate(people()):
                                        if target[i]!=3:increment[r['owner']]+=D**(tick+1)*R[target[i]]
                                    following.append((target,profile,probability,tuple(a+b for a,b in zip(cash,increment))))
            paths=following
        result=sweep_fiscal_distribution(people(),initial_labor_states={'a':'E','b':'U'},labor_matrix=P,net_rewards=R,discount=D,initial_horizon=2,destination_capacity=1,gains_per_resident=(2,2),admission_rule='uniform_lottery',ticks=2)
        expected=defaultdict(F)
        for codes,p,w,cash in paths:expected[(tuple(('E','U','N','outside')[c] for c in codes),p)]+=w
        self.assertEqual(dict(expected),{(tuple(s['labor_states']),s['profile']):F(s['probability']) for s in result['states']})
        mean=[sum(w*c[i] for _,_,w,c in paths) for i in (0,1)];raw=[[sum(w*c[i]*c[j] for _,_,w,c in paths) for j in (0,1)] for i in (0,1)]
        self.assertEqual(list(map(F,result['fiscal_total_moments']['mean'])),mean);self.assertEqual([list(map(F,row)) for row in result['fiscal_total_moments']['raw_second_moment_matrix']],raw)
        with self.assertRaises(ValueError):sweep_fiscal_distribution(people(),initial_labor_states={'a':'E','b':'U'},labor_matrix=P,net_rewards=R,discount=D,initial_horizon=2,destination_capacity=1,gains_per_resident=(2,2),revision_rule='asynchronous')

    def test_report_old_parity_cli(self):
        prior=Path('validation/synchronous_labor_exit/stress_assessment.json');before=prior.read_bytes();old=json.loads(before)
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/sequential_labor_exit/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        for admission,cases in result['cases']['synchronous'].items():
            for capacity,case in cases.items():
                for key in ('states','fiscal_ledger','fiscal_total_moments'):self.assertEqual(case[key],old['cases']['synchronous'][admission][capacity][key])
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.sequential_labor_exit','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-sweep.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,prior.read_bytes())

if __name__=='__main__':unittest.main()
