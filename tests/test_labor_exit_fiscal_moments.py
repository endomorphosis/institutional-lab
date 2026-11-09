from fractions import Fraction as F
from itertools import product
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,tempfile,unittest
from institutional_lab.labor_exit_fiscal_moments import fiscal_moment_distribution
from institutional_lab.labor_exit_fiscal import fiscal_distribution
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.labor_exit_fiscal_moments import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,2),0,F(1,2)),(0,F(1,2),F(1,2)))
REWARD=(1,3,2);DISCOUNT=F(1,2)
VALUES=labor_owner_values(P,REWARD,DISCOUNT,2)['state_owner_pv']
def people(values=VALUES):return [dict(id='a',owner=0,owner_pv=values[0],priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=values[1],priority=1,affordable=True,demand_H=False,demand_D=True)]
def options():return dict(initial_labor_states={'a':'E','b':'U'},labor_matrix=P,net_rewards=REWARD,discount=DISCOUNT,initial_horizon=2,destination_capacity=1,gains_per_resident=(2,2),ticks=2)

class FiscalMomentTests(unittest.TestCase):
    def test_independent_unmerged_labor_flow_paths(self):
        paths=[((0,1),'HH',F(1),(F(0),F(0)))]
        for tick in range(2):
            following=[]
            for codes,profile,weight,cash in paths:
                remaining=[dict(r,owner_pv=VALUES[codes[i]]) for i,r in enumerate(people()) if codes[i]!=3];free=1-codes.count(3)
                for owner in (0,1):
                    choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[]
                    for p in choices:
                        counter=simulate_stock(remaining,destination_capacity=free,policies=[p])
                        utilities.append(F(counter['final_remaining_owner_pv'][owner])+(2*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                    ties=utilities.count(max(utilities))
                    for p,u in zip(choices,utilities):
                        branch=(F(1,20)+(F(9,10)/ties if u==max(utilities) else 0))/2
                        gains=[DISCOUNT**tick*2*sum(r['owner']==i for r in remaining) if p[i]=='D' else F(0) for i in (0,1)]
                        moved=simulate_stock(remaining,destination_capacity=free,policies=[p])['final_destination_ids'];after=tuple(3 if r['id'] in moved else codes[i] for i,r in enumerate(people()))
                        for target in product(range(4),repeat=2):
                            probability=weight*branch
                            for a,b in zip(after,target):probability*=F(b==3) if a==3 else (P[a][b] if b<3 else 0)
                            if probability:
                                increment=list(gains)
                                for i,r in enumerate(people()):
                                    if target[i]!=3:increment[r['owner']]+=DISCOUNT**(tick+1)*REWARD[target[i]]
                                following.append((target,p,probability,tuple(a+b for a,b in zip(cash,increment))))
            paths=following
        self.assertEqual(sum(path[2] for path in paths),1)
        mean=[sum(w*c[i] for _,_,w,c in paths) for i in (0,1)]
        raw=[[sum(w*c[i]*c[j] for _,_,w,c in paths) for j in (0,1)] for i in (0,1)]
        covariance=[[raw[i][j]-mean[i]*mean[j] for j in (0,1)] for i in (0,1)]
        result=fiscal_moment_distribution(people(),**options());moments=result['fiscal_total_moments']
        self.assertEqual(list(map(F,moments['mean'])),mean)
        self.assertEqual([list(map(F,row)) for row in moments['raw_second_moment_matrix']],raw)
        self.assertEqual([list(map(F,row)) for row in moments['covariance_matrix']],covariance)
        self.assertEqual(F(moments['aggregate_total_variance']),sum(map(sum,covariance)))
        old=fiscal_distribution(people(),**options());self.assertEqual(moments['mean'],old['fiscal_ledger']['expected_discounted_total'])

    def test_deterministic_zero_guards_and_psd(self):
        for ticks in (0,1,2):
            values=labor_owner_values(P,(2,2,2),F(1,2),2)['state_owner_pv']
            result=fiscal_moment_distribution(people(values),**dict(options(),net_rewards=(2,2,2),destination_capacity=0,gains_per_resident=(0,0),ticks=ticks))
            self.assertEqual(result['fiscal_total_moments']['covariance_matrix'],[['0','0'],['0','0']])
            self.assertEqual(result['fiscal_total_moments']['aggregate_total_variance'],'0')
        zero=fiscal_moment_distribution(people((0,0,0)),**dict(options(),discount=0,gains_per_resident=(0,0)))
        self.assertEqual(zero['fiscal_total_moments']['mean'],['0','0'])
        for changed in (dict(ticks=True),dict(ticks=4),dict(discount=True),dict(net_rewards=(True,1,2)),dict(valuation_mode='bad')):
            with self.assertRaises(ValueError):fiscal_moment_distribution(people(),**dict(options(),**changed))
        with patch('institutional_lab.evolving_labor_exit.RESULT_BITS',3):
            with self.assertRaisesRegex(ValueError,'bit budget'):fiscal_moment_distribution(people(),**options())

    def test_report_means_psd_cli_and_old_parity(self):
        prior=Path('validation/labor_exit_fiscal/stress_assessment.json');before=prior.read_bytes();old=json.loads(before)
        report=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/labor_exit_fiscal_moments/stress_assessment.json').read_text())
        for k,v in report.items():self.assertEqual(retained[k],v)
        for mode,cases in report['cases'].items():
            for cap,result in cases.items():
                self.assertEqual(result['fiscal_ledger'],old['cases'][mode][cap]['fiscal_ledger'])
                m=result['fiscal_total_moments'];cov=[list(map(F,row)) for row in m['covariance_matrix']]
                self.assertEqual(m['mean'],result['fiscal_ledger']['expected_discounted_total'])
                self.assertEqual(cov[0][1],cov[1][0]);self.assertGreaterEqual(cov[0][0],0);self.assertGreaterEqual(cov[1][1],0)
                self.assertEqual(F(m['covariance_determinant']),cov[0][0]*cov[1][1]-cov[0][1]**2);self.assertGreaterEqual(F(m['covariance_determinant']),0)
                self.assertEqual(F(m['aggregate_total_variance']),sum(map(sum,cov)))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.labor_exit_fiscal_moments','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-moments.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,prior.read_bytes())

if __name__=='__main__':unittest.main()
