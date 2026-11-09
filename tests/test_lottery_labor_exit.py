from fractions import Fraction as F
from itertools import product,combinations
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,tempfile,unittest
from institutional_lab.exit_admission import admission_decision
from institutional_lab.lottery_labor_exit import admission_fiscal_distribution
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from empirical.v24.lottery_labor_exit import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,2),0,F(1,2)),(0,F(1,2),F(1,2)))
R=(1,3,2);D=F(1,2);V=labor_owner_values(P,R,D,2)['state_owner_pv']
def people():return [dict(id='a',owner=0,owner_pv=V[0],priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=V[1],priority=1,affordable=True,demand_H=False,demand_D=True)]
def options():return dict(initial_labor_states={'a':'E','b':'U'},labor_matrix=P,net_rewards=R,discount=D,initial_horizon=2,destination_capacity=1,gains_per_resident=(2,2),initial_profile='DD',ticks=2)
def subsets(rows,profile,free):
    eligible=[r['id'] for r in rows if r['affordable'] and r['demand_'+profile[r['owner']]]]
    return list(combinations(eligible,min(free,len(eligible))))

class LotteryTests(unittest.TestCase):
    def test_expected_utilities_symmetry_invariance_guards(self):
        people0=people();decision=admission_decision(people0,free_capacity=1,gains_per_resident=(2,2),admission_rule='uniform_lottery')
        self.assertEqual([r['probability'] for r in decision['allocation_outcomes']['DD']],[F(1,2)]*2)
        self.assertEqual(decision['payoffs']['DD'],tuple(r['owner_pv']/2+2 for r in people0))
        before=deepcopy(people0);base=admission_fiscal_distribution(people0,**options())
        self.assertEqual(base,admission_fiscal_distribution(list(reversed(people0)),**options()))
        changed=deepcopy(people0);changed[0]['priority']=1;changed[1]['priority']=0
        other=admission_fiscal_distribution(changed,**options())
        for key in ('per_resident_moved_probability','fiscal_ledger','fiscal_total_moments'):self.assertEqual(base[key],other[key])
        def state_map(result):return {(tuple(sorted(zip(result['canonical_resident_ids'],row['labor_states']))),row['profile']):row['probability'] for row in result['states']}
        self.assertEqual(state_map(base),state_map(other));self.assertEqual(before,people0)
        symmetric=people();symmetric[1]['owner_pv']=V[0]
        same=admission_fiscal_distribution(symmetric,**dict(options(),initial_labor_states={'a':'E','b':'E'}))
        self.assertEqual(same['per_resident_moved_probability']['a'],same['per_resident_moved_probability']['b'])
        self.assertEqual(*same['fiscal_total_moments']['mean'])
        for capacity in (0,2):
            one=admission_fiscal_distribution(people(),**dict(options(),destination_capacity=capacity),admission_rule='priority')
            two=admission_fiscal_distribution(people(),**dict(options(),destination_capacity=capacity))
            for key in ('states','fiscal_ledger','fiscal_total_moments'):self.assertEqual(one[key],two[key])
        for rule in (True,'bad'):
            with self.assertRaises(ValueError):admission_decision(people(),free_capacity=1,gains_per_resident=(2,2),admission_rule=rule)
        with self.assertRaises(ValueError):admission_decision(people()*2,free_capacity=1,gains_per_resident=(2,2),admission_rule='uniform_lottery')
        with self.assertRaises(ValueError):admission_decision(people(),free_capacity=True,gains_per_resident=(2,2),admission_rule='uniform_lottery')
        with patch('institutional_lab.exit_admission.RESULT_BITS',1):
            with self.assertRaisesRegex(ValueError,'bit budget'):admission_decision(people(),free_capacity=1,gains_per_resident=(2,2),admission_rule='uniform_lottery')

    def test_unmerged_policy_lottery_labor_flow_oracle(self):
        paths=[((0,1),'DD',F(1),(F(0),F(0)))]
        for tick in range(2):
            following=[]
            for codes,profile,weight,cash in paths:
                remaining=[dict(r,owner_pv=V[codes[i]]) for i,r in enumerate(people()) if codes[i]!=3];free=1-codes.count(3)
                for owner in (0,1):
                    choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[]
                    for p in choices:
                        draws=subsets(remaining,p,free)
                        retained=sum(sum((r['owner_pv'] for r in remaining if r['owner']==owner and r['id'] not in draw),F(0)) for draw in draws)/len(draws)
                        utilities.append(retained+(2*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                    ties=utilities.count(max(utilities))
                    for p,u in zip(choices,utilities):
                        action=(F(1,20)+(F(9,10)/ties if u==max(utilities) else 0))/2
                        gains=[D**tick*2*sum(r['owner']==i for r in remaining) if p[i]=='D' else F(0) for i in (0,1)]
                        draws=subsets(remaining,p,free)
                        for draw in draws:
                            after=tuple(3 if r['id'] in draw else codes[i] for i,r in enumerate(people()))
                            for target in product(range(4),repeat=2):
                                probability=weight*action/len(draws)
                                for a,b in zip(after,target):probability*=F(b==3) if a==3 else (P[a][b] if b<3 else 0)
                                if probability:
                                    increment=list(gains)
                                    for i,r in enumerate(people()):
                                        if target[i]!=3:increment[r['owner']]+=D**(tick+1)*R[target[i]]
                                    following.append((target,p,probability,tuple(a+b for a,b in zip(cash,increment))))
            paths=following
        expected=defaultdict(F)
        for codes,p,w,cash in paths:expected[(tuple(('E','U','N','outside')[c] for c in codes),p)]+=w
        result=admission_fiscal_distribution(people(),**options())
        self.assertEqual(dict(expected),{(tuple(s['labor_states']),s['profile']):F(s['probability']) for s in result['states']})
        moments=result['fiscal_total_moments'];mean=[sum(w*c[i] for _,_,w,c in paths) for i in (0,1)]
        raw=[[sum(w*c[i]*c[j] for _,_,w,c in paths) for j in (0,1)] for i in (0,1)]
        self.assertEqual(list(map(F,moments['mean'])),mean);self.assertEqual([list(map(F,row)) for row in moments['raw_second_moment_matrix']],raw)

    def test_report_parity_and_cli(self):
        prior=Path('validation/labor_exit_fiscal_moments/stress_assessment.json');before=prior.read_bytes();old=json.loads(before)
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/lottery_labor_exit/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        for cap,case in result['cases']['priority'].items():
            for key in ('states','fiscal_ledger','fiscal_total_moments'):self.assertEqual(case[key],old['cases']['rolling'][cap][key]);self.assertEqual(case[key],result['cases']['uniform_lottery'][cap][key])
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.lottery_labor_exit','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-lottery.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,prior.read_bytes())

if __name__=='__main__':unittest.main()
