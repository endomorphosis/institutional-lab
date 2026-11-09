from fractions import Fraction as F
from itertools import product,combinations
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,tempfile,unittest
from institutional_lab.policy_revision import revision_branches
from institutional_lab.synchronous_labor_exit import revision_fiscal_distribution
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from empirical.v24.synchronous_labor_exit import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,2),0,F(1,2)),(0,F(1,2),F(1,2)))
R=(1,3,2);D=F(1,2);V=labor_owner_values(P,R,D,2)['state_owner_pv']
def people():return [dict(id='a',owner=0,owner_pv=V[0],priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=V[1],priority=1,affordable=True,demand_H=False,demand_D=True)]
def subsets(rows,p,free):
    eligible=[r['id'] for r in rows if r['affordable'] and r['demand_'+p[r['owner']]]]
    return list(combinations(eligible,min(free,len(eligible))))

class SynchronousTests(unittest.TestCase):
    def test_old_profile_noise_ties_and_guards(self):
        payoffs={'HH':(0,0),'HD':(1,1),'DH':(1,1),'DD':(0,0)}
        sync=dict(revision_branches(payoffs,profile='HH',epsilon=F(1,10),revision_rule='synchronous'))
        self.assertEqual(sync,{'HH':F(1,400),'HD':F(19,400),'DH':F(19,400),'DD':F(361,400)})
        asynchronous=dict(revision_branches(payoffs,profile='HH',epsilon=F(1,10),revision_rule='asynchronous'))
        self.assertNotIn('DD',asynchronous)
        for table,noise in ((payoffs,1),({p:(0,0) for p in payoffs},F(1,10))):
            self.assertEqual(dict(revision_branches(table,profile='HH',epsilon=noise,revision_rule='synchronous')),{p:F(1,4) for p in payoffs})
        for change in (dict(profile='X'),dict(epsilon=True),dict(epsilon=0),dict(epsilon=F(1,2**33)),dict(revision_rule='bad')):
            args=dict(profile='HH',epsilon=F(1,10),revision_rule='synchronous');args.update(change)
            with self.assertRaises(ValueError):revision_branches(payoffs,**args)
        with self.assertRaises(ValueError):revision_branches(dict(payoffs,HH=(.1,0)),profile='HH',epsilon=1,revision_rule='synchronous')
        with self.assertRaises(ValueError):revision_branches({'HH':(0,0)},profile='HH',epsilon=1,revision_rule='synchronous')
        with patch('institutional_lab.policy_revision.RESULT_BITS',2):
            with self.assertRaisesRegex(ValueError,'bit budget'):revision_branches(payoffs,profile='HH',epsilon=F(1,10),revision_rule='synchronous')

    def test_independent_full_branch_lottery_labor_fiscal_oracle(self):
        paths=[((0,1),'HH',F(1),(F(0),F(0)))]
        for tick in range(2):
            following=[]
            for codes,old,weight,cash in paths:
                remaining=[dict(r,owner_pv=V[codes[i]]) for i,r in enumerate(people()) if codes[i]!=3];free=1-codes.count(3)
                probabilities=[]
                for owner in (0,1):
                    choices=[a+old[1] if owner==0 else old[0]+a for a in 'HD'];utilities=[]
                    for p in choices:
                        draws=subsets(remaining,p,free)
                        retained=sum(sum((r['owner_pv'] for r in remaining if r['owner']==owner and r['id'] not in draw),F(0)) for draw in draws)/len(draws)
                        utilities.append(retained+(2*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                    ties=utilities.count(max(utilities));probabilities.append([F(1,20)+(F(9,10)/ties if u==max(utilities) else 0) for u in utilities])
                for a,b in product(range(2),repeat=2):
                    p='HD'[a]+'HD'[b];policy_probability=probabilities[0][a]*probabilities[1][b]
                    gains=[D**tick*2*sum(r['owner']==i for r in remaining) if p[i]=='D' else F(0) for i in (0,1)];draws=subsets(remaining,p,free)
                    for draw in draws:
                        after=tuple(3 if r['id'] in draw else codes[i] for i,r in enumerate(people()))
                        for target in product(range(4),repeat=2):
                            probability=weight*policy_probability/len(draws)
                            for a,b in zip(after,target):probability*=F(b==3) if a==3 else (P[a][b] if b<3 else 0)
                            if probability:
                                increment=list(gains)
                                for i,r in enumerate(people()):
                                    if target[i]!=3:increment[r['owner']]+=D**(tick+1)*R[target[i]]
                                following.append((target,p,probability,tuple(a+b for a,b in zip(cash,increment))))
            paths=following
        result=revision_fiscal_distribution(people(),initial_labor_states={'a':'E','b':'U'},labor_matrix=P,net_rewards=R,discount=D,initial_horizon=2,destination_capacity=1,gains_per_resident=(2,2),admission_rule='uniform_lottery',ticks=2)
        expected=defaultdict(F)
        for codes,p,w,c in paths:expected[(tuple(('E','U','N','outside')[x] for x in codes),p)]+=w
        self.assertEqual(dict(expected),{(tuple(r['labor_states']),r['profile']):F(r['probability']) for r in result['states']})
        mean=[sum(w*c[i] for _,_,w,c in paths) for i in (0,1)];raw=[[sum(w*c[i]*c[j] for _,_,w,c in paths) for j in (0,1)] for i in (0,1)]
        self.assertEqual(list(map(F,result['fiscal_total_moments']['mean'])),mean)
        self.assertEqual([list(map(F,row)) for row in result['fiscal_total_moments']['raw_second_moment_matrix']],raw)

    def test_report_old_parity_cli(self):
        oldpath=Path('validation/lottery_labor_exit/stress_assessment.json');before=oldpath.read_bytes();old=json.loads(before)
        report=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/synchronous_labor_exit/stress_assessment.json').read_text())
        for k,v in report.items():self.assertEqual(retained[k],v)
        for rule,cases in report['cases']['asynchronous'].items():
            for cap,case in cases.items():
                for key in ('states','fiscal_ledger','fiscal_total_moments'):self.assertEqual(case[key],old['cases'][rule][cap][key])
        for capacity in ('0','2'):
            for key in ('states','fiscal_ledger','fiscal_total_moments'):self.assertEqual(report['cases']['synchronous']['priority'][capacity][key],report['cases']['synchronous']['uniform_lottery'][capacity][key])
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.synchronous_labor_exit','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-sync.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,oldpath.read_bytes())

if __name__=='__main__':unittest.main()
