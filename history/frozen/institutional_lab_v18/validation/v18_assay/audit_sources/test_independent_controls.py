"""Additional seed-zero unit controls; never a main assay runner."""
import unittest
from dataclasses import replace
from fractions import Fraction as F
from validation.v17_mechanisms.common_fixture import make_world
from validation.v17_assay.ledgers import capture,row
from validation.v18_assay.policies import original_actor_financial_value

class IndependentControls(unittest.TestCase):
    def test_legacy_rival_office_action_survives_replacement(self):
        w,_=make_world(probability=0,audit_effective=False)
        old=w.executives[1]
        w.pending_removals[1]=dict(pid=old,effective_tick=1)
        w.set_actions([dict(rebate=0,divert=False),dict(rebate=0,divert=True),dict(rebate=0,divert=False)])
        w.step()
        new=w.executives[1]
        self.assertNotEqual(old,new)
        self.assertTrue(any(e['event']=='executive_diversion' and e['pid']==new for e in w.mechanism_events))
        self.assertFalse(any(e['event']=='executive_diversion' and e['pid']==old for e in w.mechanism_events))

    def test_paid_barrier_passes_complete_inherited_tick_ledger(self):
        w,_=make_world(probability=0,exit_enabled=True)
        w.mechanism_config=replace(w.mechanism_config,owner_exit_restriction_enabled=True)
        for p in w.living():
            excess=max(0,p.food-3);p.food-=excess;w.societies[p.society]['bank']+=excess
        w.check()
        a=[dict(rebate=0,divert=False,restrict_exit=i==0) for i in range(3)]
        w.set_actions(a);before=capture(w);w.step();observed=row(w,before)
        self.assertTrue(observed['invariants_pass'])
        self.assertEqual(sum(e['event']=='exit_barrier_committed' for e in observed['mechanism_events']),1)
        self.assertEqual(observed['sites'][0]['governance_food'],3)

    def test_funded_destination_quote_charges_food_and_lost_harvest_worker(self):
        w,_=make_world(probability=0,exit_enabled=True)
        w.mechanism_config=replace(w.mechanism_config,owner_exit_restriction_enabled=True)
        for p in w.living():
            p.last_cooperated=True
            extra=max(0,p.food-3);p.food-=extra;w.societies[p.society]['bank']+=extra
        h=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        baseline=w.admission_quote(h,1)
        a=[dict(rebate=0,divert=False) for _ in range(3)];a[1]['restrict_exit']=True;w.set_actions(a)
        charged=w.admission_quote(h,1)
        self.assertEqual(charged['opening_food'],baseline['opening_food']+1)
        self.assertEqual(charged['governance_food'],baseline['governance_food']+1)
        self.assertEqual(len(charged['governance_workers']),len(baseline['governance_workers'])+1)
        self.assertEqual(len(charged['harvest_workers']),len(baseline['harvest_workers'])-1)
        self.assertLess(charged['projected_closing_bank'],baseline['projected_closing_bank'])
        w.check()

    def test_financial_value_matches_independent_flow_extraction(self):
        w,_=make_world(probability=0,audit_effective=False)
        pid=w.executives[0]
        for _ in range(3):
            w.set_actions([dict(rebate=1,divert=True,divert_actor=pid),dict(rebate=0,divert=False),dict(rebate=0,divert=False)])
            w.step()
        positive={'executive_stipend','executive_diversion','dividend','claim_escrow_release','resident_rebate'}
        # The personal-flow layer is an independent bookkeeping representation.
        expected=F(0)
        for e in w.mechanism_events:
            if e['event']!='personal_food_flow' or e.get('pid')!=pid or not 1<=e['tick']<=3:continue
            if e['kind'] in positive: expected+=F(19,20)**(e['tick']-1)*e['credit']
            elif e['kind'] in {'opening_industry','opening_governance','migration_cost'}: expected-=F(19,20)**(e['tick']-1)*e['debit']
        self.assertEqual(original_actor_financial_value(w.mechanism_events,pid,1,3),expected)

if __name__=='__main__':unittest.main()
