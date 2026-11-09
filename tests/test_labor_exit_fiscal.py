from fractions import Fraction as F
from itertools import product
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,tempfile,unittest
from institutional_lab.labor_exit_fiscal import fiscal_distribution
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.labor_exit_fiscal import assessment
from empirical.v22.evaluate import ROOT

I=((1,0,0),(0,1,0),(0,0,1))
def resident(label,owner,value,priority):return dict(id=label,owner=owner,owner_pv=value,priority=priority,affordable=True,demand_H=False,demand_D=True)

class FiscalTests(unittest.TestCase):
    def test_one_tick_timing_zero_discount_and_no_exit(self):
        matrix=((0,1,0),(1,0,0),(0,0,1));person=[resident('a',0,4,0)]
        options=dict(initial_labor_states={'a':'E'},labor_matrix=matrix,net_rewards=(2,8,1),discount=F(1,2),initial_horizon=1,gains_per_resident=(5,0),epsilon=1,ticks=1)
        result=fiscal_distribution(person,destination_capacity=1,**options)['fiscal_ledger']
        self.assertEqual(result['expected_discounted_extraction_gain'],['5/4','0'])
        self.assertEqual(result['expected_discounted_net_receipts'],['3','0'])
        self.assertEqual(result['expected_discounted_total'],['17/4','0'])
        blocked=fiscal_distribution(person,destination_capacity=0,**options)['fiscal_ledger']
        self.assertEqual(blocked['expected_discounted_net_receipts'],['4','0'])
        zero=fiscal_distribution([resident('a',0,0,0)],destination_capacity=1,**dict(options,discount=0,ticks=3))['fiscal_ledger']
        self.assertEqual(zero['expected_discounted_extraction_gain'],['5/4','0']);self.assertEqual(zero['expected_discounted_net_receipts'],['0','0'])
        self.assertEqual(zero['expected_discounted_total'],['5/4','0'])

    def test_independent_exhaustive_flow_oracle(self):
        # Identity and delta1/2,H2 yield values r*(1/2+1/4).
        people=[resident('a',0,F(3,4),0),resident('b',1,F(3,2),1)]
        totals_gain=[F(0),F(0)];totals_reward=[F(0),F(0)]
        for path in product(product((0,1),'HD'),repeat=2):
            remaining=people;profile='HH';occupied=0;probability=F(1);gains=[F(0),F(0)];receipts=[F(0),F(0)]
            for tick,(owner,action) in enumerate(path):
                choices=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[]
                for p in choices:
                    step=simulate_stock(remaining,destination_capacity=1-occupied,policies=[p])
                    utilities.append(F(step['final_remaining_owner_pv'][owner])+(sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                ties=utilities.count(max(utilities));u=utilities['HD'.index(action)]
                probability*=F(1,2)*(F(1,20)+(F(9,10)/ties if u==max(utilities) else 0))
                profile=action+profile[1] if owner==0 else profile[0]+action
                for i in (0,1):
                    if profile[i]=='D':gains[i]+=F(1,2)**tick*sum(r['owner']==i for r in remaining)
                moved=simulate_stock(remaining,destination_capacity=1-occupied,policies=[profile])['final_destination_ids'];occupied+=len(moved)
                remaining=[r for r in remaining if r['id'] not in moved]
                for r in remaining:receipts[r['owner']]+=F(1,2)**(tick+1)*(1 if r['id']=='a' else 2)
            for i in (0,1):totals_gain[i]+=probability*gains[i];totals_reward[i]+=probability*receipts[i]
        result=fiscal_distribution(people,initial_labor_states={'a':'E','b':'U'},labor_matrix=I,net_rewards=(1,2,3),discount=F(1,2),initial_horizon=2,destination_capacity=1,gains_per_resident=(1,1),ticks=2)
        ledger=result['fiscal_ledger'];self.assertEqual(list(map(F,ledger['expected_discounted_extraction_gain'])),totals_gain)
        self.assertEqual(list(map(F,ledger['expected_discounted_net_receipts'])),totals_reward)
        self.assertEqual(list(map(F,ledger['expected_discounted_total'])),[a+b for a,b in zip(totals_gain,totals_reward)])
        self.assertTrue(ledger['terminal_continuation_value_excluded'])

    def test_guards_zero_ticks_and_result_budget(self):
        options=dict(initial_labor_states={'a':'E'},labor_matrix=I,net_rewards=(1,2,3),discount=1,initial_horizon=2,destination_capacity=1,gains_per_resident=(1,1),ticks=2)
        for change in (dict(valuation_mode='other'),dict(initial_horizon=True),dict(discount=True),dict(net_rewards=(-1,2,3)),dict(ticks=4),dict(ticks=True),dict(valuation_mode='declining',initial_horizon=1)):
            with self.assertRaises(ValueError):fiscal_distribution([resident('a',0,2,0)],**dict(options,**change))
        with patch('institutional_lab.evolving_labor_exit.RESULT_BITS',3):
            with self.assertRaisesRegex(ValueError,'bit budget'):fiscal_distribution([resident('a',0,2,0)],**options)
        zero=fiscal_distribution([resident('a',0,2,0)],**dict(options,ticks=0))['fiscal_ledger']
        self.assertEqual(zero['opportunities'],[]);self.assertEqual(zero['expected_discounted_total'],['0','0'])

    def test_report_cli_prior_preservation(self):
        prior=Path('validation/declining_labor_exit/stress_assessment.json');before=prior.read_bytes()
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/labor_exit_fiscal/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        for cases in result['cases'].values():
            for report in cases.values():
                ledger=report['fiscal_ledger']
                for i in (0,1):
                    self.assertEqual(sum(F(r['discounted_extraction_gain'][i])+F(r['discounted_next_period_net_receipts'][i]) for r in ledger['opportunities']),F(ledger['expected_discounted_total'][i]))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.labor_exit_fiscal','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-fiscal.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,prior.read_bytes())

if __name__=='__main__':unittest.main()
