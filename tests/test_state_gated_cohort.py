import copy
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.state_gated_cohort import simulate_state_gated_cohort,gated_ensemble
from institutional_lab.cohort_labor_exit import simulate_cohort
from institutional_lab.lottery_cohort import simulate_lottery_cohort
from empirical.v24.state_gated_cohort import assessment
from empirical.v22.evaluate import ROOT

NEUTRAL={s:dict(affordable=True,demand_H=True,demand_D=True) for s in 'EUN'}
GATES={s:dict(v,affordable=s!='U') for s,v in NEUTRAL.items()}
R=[dict(id=f'r{i}',owner=i%2,labor_state='U' if i%2 else 'E',priority=i,affordable=True,demand_H=True,demand_D=True) for i in range(6)]
C=dict(labor_matrix=((F(1,2),F(1,2),0),(F(1,3),F(2,3),0),(0,0,1)),net_rewards=(2,1,0),discount=F(1,2),initial_horizon=2,destination_capacity=3,gains_per_resident=(1,1),ticks=3,epsilon=F(1,10),initial_profile='HH')

class GateTests(unittest.TestCase):
    def test_timing_baseline_and_guards(self):
        person=[dict(R[0],labor_state='U')];config=dict(C,labor_matrix=((1,0,0),(1,0,0),(0,0,1)),destination_capacity=1,ticks=2)
        result=simulate_state_gated_cohort(person,state_gates=GATES,admission_rule='priority',seed=0,**config)
        self.assertEqual(result['history'][0]['new_departure_ids'],[]);self.assertEqual(result['history'][0]['post_residents'][0]['labor_state'],'E')
        self.assertEqual(result['history'][1]['new_departure_ids'],['r0'])
        self.assertFalse(result['history'][0]['effective_pre_policy_flags']['r0']['affordable']);self.assertTrue(result['history'][1]['effective_pre_policy_flags']['r0']['affordable'])
        self.assertTrue(result['history'][0]['post_residents'][0]['affordable'])
        blocked=simulate_state_gated_cohort([dict(person[0],affordable=False)],state_gates=GATES,admission_rule='priority',seed=0,**config)
        self.assertEqual(blocked['departed_residents'],[])
        empty=simulate_state_gated_cohort([],state_gates=GATES,admission_rule='priority',seed=0,**config);self.assertEqual(empty['discounted_total'],['0','0'])
        for table in (None,{},dict(NEUTRAL,X=NEUTRAL['E']),dict(NEUTRAL,U=dict(NEUTRAL['U'],affordable=1)),dict(NEUTRAL,U=dict(NEUTRAL['U'],demand_H=True,demand_D=False))):
            with self.assertRaises(ValueError):simulate_state_gated_cohort(R,state_gates=table,admission_rule='priority',seed=0,**C)
        with self.assertRaises(ValueError):simulate_state_gated_cohort(R,state_gates=GATES,admission_rule=True,seed=0,**C)
        with self.assertRaises(ValueError):gated_ensemble(R,state_gates=GATES,admission_rule='priority',seeds=[1,1],configuration=C)

    def test_neutral_parity_and_independent_static_step_replay(self):
        originals=copy.deepcopy((R,GATES,C));global_rng=random.getstate()
        for rule,simulator in (('priority',simulate_cohort),('uniform_lottery',simulate_lottery_cohort)):
            legacy=simulator(R,seed=7,**C);neutral=simulate_state_gated_cohort(R,state_gates=NEUTRAL,admission_rule=rule,seed=7,**C)
            for row in neutral['history']:row.pop('effective_pre_policy_flags')
            for key in ('history','discounted_total','departed_residents','remaining_residents'):self.assertEqual(neutral[key],legacy[key])
            for seed in range(8):
                full=simulate_state_gated_cohort(R,state_gates=GATES,admission_rule=rule,seed=seed,**C)
                rng=random.Random(seed);current=copy.deepcopy(R);profile='HH';occupied=0;cash=[F(0),F(0)]
                baseline={r['id']:r for r in R}
                for t,row in enumerate(full['history']):
                    effective=[dict(r,**{k:r[k] and GATES[r['labor_state']][k] for k in ('affordable','demand_H','demand_D')}) for r in current]
                    with patch('institutional_lab.cohort_labor_exit.Random',return_value=rng):
                        step=simulator(effective,seed=seed,**dict(C,ticks=1,destination_capacity=3-occupied,initial_profile=profile))
                    self.assertEqual(row['counterfactual_payoffs'],step['history'][0]['counterfactual_payoffs']);self.assertEqual(row['new_departure_ids'],step['history'][0]['new_departure_ids'])
                    occupied+=len(step['departed_residents']);profile=step['terminal_profile']
                    current=[dict(baseline[r['id']],labor_state=r['labor_state']) for r in step['remaining_residents']]
                    self.assertEqual(row['post_residents'],current)
                    cash=[cash[i]+F(1,2)**t*F(step['discounted_total'][i]) for i in (0,1)]
                self.assertEqual(list(map(F,full['discounted_total'])),cash)
        self.assertEqual((R,GATES,C),originals);self.assertEqual(random.getstate(),global_rng)

    def test_provenance_report_and_cli(self):
        saved=json.loads(Path('validation/state_gated_cohort/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        for rule in ('priority','uniform_lottery'):
            for cap in ('0','5','20'):
                a=saved['cases']['U_unaffordable'][rule][cap];b=saved['cases']['U_no_demand'][rule][cap]
                self.assertEqual(a['summary'],b['summary']);self.assertNotEqual(a['configuration_sha256'],b['configuration_sha256'])
                self.assertNotEqual(a['runs'][0]['trajectory_sha256'],b['runs'][0]['trajectory_sha256'])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.state_gated_cohort','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
