from fractions import Fraction as F
from itertools import product
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch
import json,subprocess,sys,tempfile,unittest
from institutional_lab.declining_labor_exit import declining_distribution
from institutional_lab.shared_exit_stock import simulate_stock
from institutional_lab.evolving_labor_exit import evolving_distribution
from empirical.v24.declining_labor_exit import assessment
from empirical.v22.evaluate import ROOT

I=((1,0,0),(0,1,0),(0,0,1))
def resident(label,owner,value,priority):return dict(id=label,owner=owner,owner_pv=value,priority=priority,affordable=True,demand_H=False,demand_D=True)

class AgingTests(unittest.TestCase):
    def test_identity_formula_terminal_zero_and_changing_decision(self):
        person=[resident('a',0,3,0)]
        result=declining_distribution(person,initial_labor_states={'a':'E'},labor_matrix=I,net_rewards=(1,2,3),discount=1,initial_horizon=3,destination_capacity=1,gains_per_resident=(F(5,2),0),ticks=2)
        self.assertEqual([r['state_owner_pv'] for r in result['valuation_schedule']],[['3','6','9'],['2','4','6'],['1','2','3']])
        self.assertEqual(F(result['per_resident_moved_probability']['a']),1-F(39,40)*F(21,40))
        rolling=evolving_distribution(person,initial_labor_states={'a':'E'},labor_matrix=I,state_owner_values=(3,6,9),destination_capacity=1,gains_per_resident=(F(5,2),0),ticks=2)
        self.assertEqual(F(rolling['per_resident_moved_probability']['a']),1-F(39,40)**2)
        terminal=declining_distribution(person,initial_labor_states={'a':'E'},labor_matrix=I,net_rewards=(1,2,3),discount=1,initial_horizon=3,destination_capacity=0,gains_per_resident=(0,0),ticks=3)
        self.assertEqual(terminal['expected_current_remaining_owner_pv'],['0','0']);self.assertEqual(terminal['expected_origin_counts'],['1','0'])
        half=declining_distribution([resident('a',0,F(7,8),0)],initial_labor_states={'a':'E'},labor_matrix=I,net_rewards=(1,2,3),discount=F(1,2),initial_horizon=3,destination_capacity=0,gains_per_resident=(0,0),ticks=1)
        self.assertEqual(half['expected_current_remaining_owner_pv'],['3/4','0'])

    def test_exhaustive_two_tick_oracle(self):
        people=[resident('a',0,2,0),resident('b',1,6,1)];expected=defaultdict(F)
        for path in product(product((0,1),'HD'),repeat=2):
            remaining=people;profile='HH';occupied=0;probability=F(1)
            for tick,(owner,action) in enumerate(path):
                remaining=[dict(r,owner_pv=(2-tick)*(1 if r['id']=='a' else 3)) for r in remaining]
                options=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[]
                for p in options:
                    out=simulate_stock(remaining,destination_capacity=2-occupied,policies=[p])
                    utilities.append(F(out['final_remaining_owner_pv'][owner])+(3*sum(r['owner']==owner for r in remaining) if p[owner]=='D' else 0))
                ties=utilities.count(max(utilities));u=utilities['HD'.index(action)]
                probability*=F(1,2)*(F(1,20)+(F(9,10)/ties if u==max(utilities) else 0))
                profile=action+profile[1] if owner==0 else profile[0]+action
                moved=simulate_stock(remaining,destination_capacity=2-occupied,policies=[profile])['final_destination_ids'];occupied+=len(moved)
                remaining=[r for r in remaining if r['id'] not in moved]
            expected[(tuple(r['id'] for r in remaining),profile)]+=probability
        result=declining_distribution(people,initial_labor_states={'a':'U','b':'E'},labor_matrix=I,net_rewards=(3,1,2),discount=1,initial_horizon=2,destination_capacity=2,gains_per_resident=(3,3),ticks=2)
        actual={(tuple(r['id'] for r,state in zip(people,s['labor_states']) if state!='outside'),s['profile']):F(s['probability']) for s in result['states']}
        self.assertEqual(dict(expected),actual);self.assertEqual(sum(actual.values()),1)

    def test_guards_and_budget(self):
        options=dict(initial_labor_states={'a':'E'},labor_matrix=I,net_rewards=(1,2,3),discount=1,initial_horizon=3,destination_capacity=1,gains_per_resident=(0,0),ticks=2)
        for change in (dict(initial_horizon=True),dict(initial_horizon=13),dict(initial_horizon=1),dict(ticks=True),dict(discount=True),dict(discount=2),dict(net_rewards=(-1,2,3)),dict(net_rewards=(True,2,3))):
            with self.assertRaises(ValueError):declining_distribution([resident('a',0,3,0)],**dict(options,**change))
        with self.assertRaises(ValueError):declining_distribution([resident('a',0,4,0)],**options)
        with patch('institutional_lab.evolving_labor_exit.RESULT_BITS',3):
            with self.assertRaisesRegex(ValueError,'bit budget'):declining_distribution([resident('a',0,3,0)],**options)
        zero=declining_distribution([],initial_labor_states={},labor_matrix=I,net_rewards=(1,2,3),discount=0,initial_horizon=0,destination_capacity=0,gains_per_resident=(0,0),ticks=0)
        self.assertEqual(zero['valuation_schedule'][0]['state_owner_pv'],['0','0','0'])

    def test_report_old_parity_and_cli(self):
        prior=Path('validation/evolving_labor_exit/stress_assessment.json');before=prior.read_bytes();old=json.loads(before)
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/declining_labor_exit/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        for cap,case in result['cases'].items():self.assertEqual(case['rolling_12'],old['cases']['fitted_evolution'][cap])
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.declining_labor_exit','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-aging.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,prior.read_bytes())

if __name__=='__main__':unittest.main()
