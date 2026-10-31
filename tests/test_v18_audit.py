"""Independent seed-zero development controls; no assay or outcome selection."""
import os
from pathlib import Path
import subprocess
import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from validation.v17_mechanisms.common_fixture import make_world
from validation.v18_assay.policies import actions_at, unilateral, original_actor_financial_value

class IndependentV18Audit(unittest.TestCase):
    def test_policy_fork_changes_one_mapping_only_and_preserves_input(self):
        profile=((0,1,'first',False),(1,2,'repeated',False),(2,3,'honest',False))
        changed=unilateral(profile,1,(2,2,'delayed2',False))
        self.assertEqual(changed[0],profile[0]);self.assertEqual(changed[2],profile[2])
        self.assertEqual(profile[1],(1,2,'repeated',False))
        self.assertFalse(actions_at(changed,1)[1]['divert'])
        self.assertTrue(actions_at(changed,2)[1]['divert'])
        self.assertFalse(actions_at(changed,3)[1]['divert'])
        self.assertTrue(actions_at(profile,3)[1]['divert'])
        self.assertEqual(unilateral(profile,1,profile[1]),profile)

    def test_financial_objective_exact_identity_timing_and_no_wrapper_duplication(self):
        receipts=[]
        for kind,amount in [('executive_stipend',1),('executive_diversion',2),('dividend',3),('claim_escrow_release',4),('resident_rebate',5),('financing_contribution',6)]:
            receipts.append(dict(tick=10,pid=7,event=kind,amount=amount))
            receipts.append(dict(tick=10,pid=8,event=kind,amount=1000))
            receipts.append(dict(tick=9,pid=7,event=kind,amount=1000))
        receipts.extend([dict(tick=10,pid=7,event='personal_food_flow',kind='executive_stipend',credit=1),
                         dict(tick=10,pid=7,event='claimant_cost',amount=6),
                         dict(tick=11,pid=7,event='personal_food_flow',kind='migration_cost',debit=2),
                         dict(tick=12,pid=7,event='dividend',amount=1000)])
        self.assertEqual(original_actor_financial_value(receipts,7,10,2),F(71,10))

    def test_actor_authorization_checked_after_opening_replacement(self):
        w,_=make_world(probability=0)
        old=w.executives[0];w.pending_removals[0]=dict(pid=old,effective_tick=1)
        actions=[dict(rebate=0,divert=False) for _ in range(3)]
        actions[0]=dict(rebate=0,divert=True,divert_actor=old)
        w.set_actions(actions);w.step()
        self.assertNotEqual(w.executives[0],old)
        self.assertFalse(any(e['event']=='executive_diversion' and e['group']==0 for e in w.mechanism_events))
        self.assertTrue(any(e['event']=='executive_stipend' and e['group']==0 for e in w.mechanism_events))

    def test_barrier_real_food_worker_locality_and_expiration(self):
        w,_=make_world(probability=0,exit_enabled=True)
        w.mechanism_config=replace(w.mechanism_config,owner_exit_restriction_enabled=True)
        for p in w.living():
            excess=max(0,p.food-3);p.food-=excess;w.societies[p.society]['bank']+=excess
        w.check();actions=[dict(rebate=0,divert=False) for _ in range(3)]
        actions[0]['restrict_exit']=True
        w.set_actions(actions);before=w.outflows['governance_activity'];w.step();w.check()
        self.assertTrue(w.exit_barrier_active(0));self.assertFalse(w.exit_barrier_active(1))
        paid=next(e for e in w.mechanism_events if e['event']=='exit_barrier_committed')
        gov=next(e for e in w.circular_events if e['tick']==1 and e['event']=='governance_committed' and e['group']==0)
        self.assertEqual((gov['food'],gov['reserved_shifts']),(3,2))
        self.assertIn(paid['worker'],gov['workers'])
        self.assertEqual(w.outflows['governance_activity']-before,7)
        self.assertFalse(any(paid['worker'] in e.get('workers',[]) for e in w.circular_events if e['tick']==1 and e['event']=='plan_committed'))
        self.assertEqual(w.apply_migration(w.households(0)[0],1,False)['reason'],'funded_origin_exit_barrier')
        w.set_actions([dict(rebate=0,divert=False) for _ in range(3)]);w.step();w.check()
        self.assertFalse(w.exit_barrier_active(0))

    def test_unfunded_request_cannot_create_active_origin_barrier(self):
        w,_=make_world(probability=0,exit_enabled=True)
        w.mechanism_config=replace(w.mechanism_config,owner_exit_restriction_enabled=True)
        for site in range(3):
            p=w.living(group=site)[0];p.food+=w.societies[site]['bank'];w.societies[site]['bank']=0
        w.check();w.set_actions([dict(rebate=0,divert=False,restrict_exit=True) for _ in range(3)])
        w.step();w.check()
        self.assertFalse(any(w.exit_barrier_active(i) for i in range(3)))
        self.assertEqual(len([e for e in w.mechanism_events if e['event']=='exit_barrier_unfunded']),3)

    def test_unfunded_destination_request_does_not_change_admission_quote(self):
        w,_=make_world(probability=0,exit_enabled=True)
        w.mechanism_config=replace(w.mechanism_config,owner_exit_restriction_enabled=True)
        for p in w.living(): p.last_cooperated=True
        home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        # Exactly fund baseline opening industry + governance, not the extra bill.
        recipient=w.living(group=1)[0]
        recipient.food+=w.societies[1]['bank']-4;w.societies[1]['bank']=4
        w.check()
        base=w.admission_quote(home,1)
        self.assertEqual(base['opening_food'],4)
        self.assertIn('projected_closing_bank',base)
        actions=[dict(rebate=0,divert=False) for _ in range(3)]
        actions[1]['restrict_exit']=True;w.set_actions(actions)
        self.assertEqual(w.admission_quote(home,1),base)

    def test_unchanged_strategy_has_identical_full_state_and_rng(self):
        from validation.v17_assay.state import clone_world,state_hash
        w,_=make_world(probability=0)
        profile=tuple((0,w.executives[i],'repeated',False) for i in range(3))
        same=unilateral(profile,1,profile[1])
        a,b=clone_world(w),clone_world(w)
        for tick in range(1,4):
            a.set_actions(actions_at(profile,tick));b.set_actions(actions_at(same,tick))
            a.step();b.step()
            self.assertEqual(state_hash(a),state_hash(b))
        before=state_hash(a);a.report();self.assertEqual(state_hash(a),before)

    def test_legacy_behavior_matches_frozen_v17_with_rng(self):
        root=Path(__file__).resolve().parents[1]
        script='''import json
from validation.v17_mechanisms.common_fixture import make_world
from validation.v17_assay.state import RNG_FIELDS, typed
w,_=make_world(probability=0,exit_enabled=True)
for _ in range(3):
 w.set_actions([dict(rebate=1,divert=True),dict(rebate=0,divert=False),dict(rebate=2,divert=False)])
 w.step()
print(json.dumps(dict(report=w.report(),rng={k:typed(getattr(w,k)) for k in RNG_FIELDS}),sort_keys=True))
'''
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');results=[]
        for project in (root/'history/frozen/institutional_lab_v17', root):
            env['PYTHONPATH']=str(project)
            results.append(subprocess.check_output([sys.executable,'-B','-c',script],cwd=project,env=env))
        self.assertEqual(results[0],results[1])

if __name__=='__main__': unittest.main()
