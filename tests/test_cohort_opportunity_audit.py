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
from institutional_lab.cohort_opportunity_audit import audit_opportunities
from institutional_lab.cohort_labor_exit import simulate_cohort
from institutional_lab.state_gated_cohort import simulate_state_gated_cohort
from institutional_lab.lottery_cohort import simulate_lottery_cohort
from empirical.v24.cohort_opportunity_audit import assessment
from empirical.v22.evaluate import ROOT

I=((1,0,0),(0,1,0),(0,0,1))
C=dict(labor_matrix=I,net_rewards=(1,1,1),discount=F(1,2),initial_horizon=2,destination_capacity=1,gains_per_resident=(0,0),ticks=2,epsilon=1,initial_profile='HH',seed=7)
R=[dict(id=f'r{i}',owner=i%2,labor_state='E',priority=i,affordable=(i!=1),demand_H=(i!=0),demand_D=(i!=0)) for i in range(4)]
G={s:dict(affordable=s!='U',demand_H=True,demand_D=True) for s in 'EUN'}

class OpportunityAuditTests(unittest.TestCase):
    def test_partition_and_unique_ids(self):
        trajectory=simulate_cohort(R,**C);before=copy.deepcopy(trajectory);rng=random.getstate();result=audit_opportunities(trajectory)
        self.assertEqual(trajectory,before);self.assertEqual(random.getstate(),rng)
        self.assertEqual(result['ticks'][0]['counts'],dict(not_demanding=1,demanding_unaffordable=1,eligible_rationed=1,admitted=1))
        self.assertEqual(result['category_person_opportunities'],dict(not_demanding=2,demanding_unaffordable=2,eligible_rationed=2,admitted=1))
        self.assertEqual(result['unmet_demand_person_opportunities'],4);self.assertEqual(result['unique_ever_blocked_ids'],['r1','r3'])
        self.assertEqual(result['total_resident_opportunities'],7)
        self.assertEqual(sum(sum(sum(categories.values()) for categories in owner.values()) for owner in result['by_owner_and_current_labor_state'].values()),7)
        # No-demand takes precedence, even if also unaffordable.
        both=simulate_cohort([dict(R[0],affordable=False)],**C)
        self.assertEqual(audit_opportunities(both)['category_person_opportunities']['demanding_unaffordable'],0)
        self.assertEqual(audit_opportunities(simulate_cohort([],**C))['total_resident_opportunities'],0)
        self.assertEqual(audit_opportunities(simulate_cohort(R,**dict(C,ticks=0)))['ticks'],[])
        result['ticks'][0]['resident_ids']['admitted'].clear();self.assertEqual(trajectory,before)

    def test_state_timing_and_lottery(self):
        person=[dict(R[2],labor_state='U')]
        path=simulate_state_gated_cohort(person,state_gates=G,admission_rule='priority',**dict(C,labor_matrix=((1,0,0),(1,0,0),(0,0,1))))
        audit=audit_opportunities(path)
        self.assertEqual(audit['ticks'][0]['counts']['demanding_unaffordable'],1);self.assertEqual(audit['ticks'][1]['counts']['admitted'],1)
        self.assertEqual(audit['unique_ever_blocked_ids'],['r2'])
        lottery=audit_opportunities(simulate_lottery_cohort(R,**C));self.assertEqual(lottery['category_person_opportunities']['admitted'],1)
        self.assertEqual(lottery['category_person_opportunities']['eligible_rationed'],2)

    def test_reject_forged_histories_and_bounded_tokens(self):
        original=simulate_cohort(R,**C)
        def reject(edit):
            bad=copy.deepcopy(original);edit(bad)
            with self.assertRaises(ValueError):audit_opportunities(bad)
        reject(lambda r:r['history'].pop(0))
        reject(lambda r:r['history'].append(copy.deepcopy(r['history'][0])))
        reject(lambda r:r['history'][0]['new_departure_ids'].append('r0'))
        reject(lambda r:r['history'][0].update(destination_occupancy=0))
        reject(lambda r:r['history'][0]['pre_residents'][0].update(affordable=False))
        reject(lambda r:r['inputs'].update(discount='1e-1000000000'))
        reject(lambda r:r['inputs'].update(seed=True))
        reject(lambda r:r.update(input_sha256='f'*64))
        reject(lambda r:r.update(schema='unknown'))
        reject(lambda r:r['inputs'].update(unknown=1))
        reject(lambda r:r.update(unexpected=True))
        # Numerically equal booleans must not evade strict replay hashing.
        reject(lambda r:r['history'][0].update(destination_occupancy=True))
        with patch('institutional_lab.cohort_opportunity_audit.MAX_NODES',2):
            with self.assertRaises(ValueError):audit_opportunities(original)
        with patch('institutional_lab.cohort_opportunity_audit.MAX_TEXT',2):
            with self.assertRaises(ValueError):audit_opportunities(original)

    def test_report_reproduction_and_cli(self):
        saved=json.loads(Path('validation/cohort_opportunity_audit/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        # Normalize tuple inputs to JSON representation.
        actual=json.loads(json.dumps(actual))
        for key in actual:self.assertEqual(actual[key],saved[key])
        for rule in ('priority','uniform_lottery'):
            a=saved['cases']['U_unaffordable'][rule]['runs'];b=saved['cases']['U_no_demand'][rule]['runs']
            self.assertEqual([r['departure_ids'] for r in a],[r['departure_ids'] for r in b]);self.assertEqual([r['discounted_total'] for r in a],[r['discounted_total'] for r in b])
            self.assertGreater(sum(r['category_person_opportunities']['demanding_unaffordable'] for r in a),0)
            self.assertEqual(sum(r['category_person_opportunities']['demanding_unaffordable'] for r in b),0)
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.cohort_opportunity_audit','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
