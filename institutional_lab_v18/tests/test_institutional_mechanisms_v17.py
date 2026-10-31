"""Neutral seed0/unit controls only; no political comparison or branch search."""
import json
import inspect
import pickle
import unittest
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F

from institutional_lab.circular_recruitment import CircularRecruitmentWorld
from institutional_lab.institutional_mechanisms import institutional_world, MechanismConfig
from institutional_lab.claims_finance import gross_owner_value, owner_value
from institutional_lab.recruitment_ecology import RecruitmentConfig
from validation.v17_mechanisms.common_fixture import make_world
from validation.v16_headroom.common_fixture import technology


class InstitutionalMechanismTests(unittest.TestCase):
    def test_disabled_returns_exact_old_class_state_rng_report(self):
        c=RecruitmentConfig(conflict_enabled=False,resistance_enabled=False,social_genetics_enabled=False,
            exit_probability=0,institutional_learning=0,monitoring_cost=0)
        a=CircularRecruitmentWorld(seed=0,config=c)
        b=institutional_world(seed=0,config=c,mechanisms_enabled=False)
        self.assertIs(type(b),CircularRecruitmentWorld)
        for _ in range(8):
            aa={k:v for k,v in a.__dict__.items() if k!='technology'}
            bb={k:v for k,v in b.__dict__.items() if k!='technology'}
            self.assertEqual(pickle.dumps(aa),pickle.dumps(bb));self.assertEqual(a.report(),b.report())
            a.step();b.step()

    def test_ordinary_birth_body_is_inherited_except_explicit_hooks_order_and_quota(self):
        from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
        from institutional_lab.recruitment_ecology import RecruitmentWorld
        body=inspect.getsource(InstitutionalMechanismWorld._pair_and_reproduce)
        body=body.replace('        self._after_mortality()\n        event_start=len(self.reproductive_events)\n','')
        body=body.replace('        funded=self._ordered_birth_pairs(funded)\n        self._allocate_birth_allowances(funded)\n','')
        body=body.replace("            ceiling=self.mechanism_config.global_birth_ceiling\n            if ceiling is not None and len(self.living())>=ceiling:\n                self._mevent('birth_quota_block',parents=list(pair),reason='global_ceiling')\n                continue\n",'')
        body=body.replace('        self._after_births(event_start)\n','')
        self.assertEqual(body.strip(),inspect.getsource(RecruitmentWorld._pair_and_reproduce).strip())

    def test_signed_surplus_blocks_startup_asset_liquidation(self):
        w,_=make_world();w.step()
        self.assertEqual(len(w.living()),72)
        for gi in range(3):
            accrual=next(e for e in w.mechanism_events if e['event']=='resource_surplus_accrual' and e['group']==gi)
            settlement=next(e for e in w.mechanism_events if e['event']=='residual_settlement' and e['group']==gi)
            self.assertEqual((accrual['net_harvest'],accrual['maintenance'],accrual['ordinary_birth_cost'],accrual['industry_food'],accrual['governance_food']),(59,48,4,2,2))
            self.assertEqual(accrual['delta'],3)
            self.assertGreater(settlement['bank_before']-4,3)
            self.assertEqual(settlement['stipend'],1)
            self.assertEqual(settlement['dividends_paid'],0)
            self.assertEqual(w.operating_budgets[gi],2)
        w.check()

    def test_signed_deficit_carried_never_clipped_or_paid_from_cash(self):
        w,_=make_world();w.technology=technology(service=3)
        w.step()
        self.assertEqual(w.operating_budgets,[-5,-5,-5])
        self.assertTrue(all(s['bank']>4 for s in w.societies))
        self.assertFalse(any(e['event'] in ('dividend','executive_stipend') for e in w.mechanism_events))
        before=list(w.operating_budgets);w.step()
        for gi in range(3):
            delta=next(e['delta'] for e in w.mechanism_events if e['event']=='resource_surplus_accrual' and e['tick']==2 and e['group']==gi)
            self.assertEqual(w.operating_budgets[gi],before[gi]+delta)
        w.check()

    def test_birth_grants_actual_pairs_failed_lottery_retained_not_reclaimed(self):
        w,_=make_world(probability=0)
        # Explicit unit initial redistribution, not a developmental rescue.
        for p in w.living():
            excess=p.food-2;p.food-=excess;w.societies[p.society]['bank']+=excess
        w.check();w.step()
        allowances=[e for e in w.mechanism_events if e['event']=='birth_allowance_reconciled']
        self.assertEqual(len(allowances),3)
        self.assertEqual(sum(e['amount'] for e in allowances),12)
        self.assertTrue(all(not e['birth_occurred'] and e['retained_personal_grant']==4 for e in allowances))
        self.assertEqual(w.reproductive_metrics['births'],0)
        self.assertEqual(len(w.living()),69)
        for e in allowances:
            self.assertIn(tuple(e['parents']),w.pairs)
            self.assertTrue(all(w.people[pid].food>=2 for pid in e['parents']))
        w.check()

    def test_population_ceiling_and_natural_capacity_are_distinct_ordinary_birth_options(self):
        capped,_=make_world(ceiling=72);natural,_=make_world(ceiling=None)
        capped.step();natural.step()
        self.assertEqual(len(capped.living()),72);self.assertEqual(len(natural.living()),78)
        self.assertEqual(capped.reproductive_metrics['births'],3)
        self.assertEqual(natural.reproductive_metrics['births'],9)
        for w in (capped,natural):
            births=[e for e in w.reproductive_events if e['event']=='birth']
            self.assertEqual(w.outflows['reproduction'],4*len(births))
            self.assertTrue(all(len(e['parents'])==2 for e in births));w.check()

    def test_meals_mortality_grants_settlement_order_and_no_legacy_governance(self):
        w,_=make_world();holdings=deepcopy([s['holdings'] for s in w.societies])
        def fail(*args,**kwargs):raise AssertionError('legacy controller selected')
        w._choose_controller=fail
        w.step()
        kinds=[e['event'] for e in w.mechanism_events]
        self.assertLess(kinds.index('basic_allocation'),kinds.index('consumption'))
        self.assertLess(kinds.index('consumption'),kinds.index('birth_allowance'))
        self.assertLess(kinds.index('birth_allowance_reconciled'),kinds.index('residual_settlement'))
        self.assertEqual(holdings,[s['holdings'] for s in w.societies])
        self.assertTrue(all(s['diversion']==0 and not s['policy_counts'] for s in w.societies))
        w.check()

    def test_next_tick_removal_not_instant_or_singleton_reappointment(self):
        w,_=make_world();old=w.executives[0]
        w.set_actions([dict(rebate=0,divert=i==0) for i in range(3)])
        w.step();self.assertEqual(w.executives[0],old)
        self.assertEqual(w.pending_removals[0],dict(pid=old,effective_tick=2))
        w.set_actions([dict(rebate=0,divert=False) for _ in range(3)])
        w.step();self.assertNotEqual(w.executives[0],old)
        q,_=make_world();only=q.executives[0]
        q._eligible=lambda p:p.pid==only
        q.pending_removals[0]=dict(pid=only,effective_tick=1)
        q._apply_executive_transitions(1)
        self.assertIsNone(q.executives[0])

    def test_enabled_report_readonly_and_actual_receipts_objective_helpers(self):
        w,_=make_world()
        for _ in range(4):w.step()
        state=pickle.dumps({k:v for k,v in w.__dict__.items() if k!='technology'})
        report=w.report();json.dumps(report)
        self.assertEqual(state,pickle.dumps({k:v for k,v in w.__dict__.items() if k!='technology'}))
        # Actual event-first receipt streams must not double count personal-flow wrappers.
        gross=gross_owner_value(w.mechanism_events,horizon=4,group=0)
        net=owner_value(w.mechanism_events,horizon=4,group=0)
        self.assertEqual(gross,net)
        self.assertGreaterEqual(gross,0)

    def test_person_receipts_exact_not_changing_roster_aggregate(self):
        w,_=make_world(exit_enabled=True)
        for _ in range(4):w.step()
        for row in w.observations:
            self.assertEqual(row['stock_change'],row['credits']-row['debits'])
        self.assertEqual(sum(e['event']=='individual_food_reconciliation' for e in w.mechanism_events),4)
        w.check()

    def test_same_policy_relabel_has_same_physical_rng_trajectories(self):
        a,_=make_world();b,_=make_world()
        for society,label in zip(b.societies,('neo_monarchy','hereditary','resident_vote')):society['regime']=label
        for _ in range(4):
            a.step();b.step()
            self.assertEqual(a.people,b.people)
            self.assertEqual(a.resource_states,b.resource_states)
            self.assertEqual(a.outflows,b.outflows)
            self.assertEqual(a.mechanism_events,b.mechanism_events)
            self.assertEqual(a.rng.getstate(),b.rng.getstate())
            self.assertEqual(a.reproductive_rng.getstate(),b.reproductive_rng.getstate())

    def test_actual_guardian_child_move_is_funded_and_public_stocks_stay(self):
        w,_=make_world(exit_enabled=True)
        # Conservative unit initial reallocation, no new food or post-start rescue.
        w.people[23].food-=4;w.people[8].food+=4;w.check()
        w.step()
        household=next(h for h in w.households(0) if h[0]==8)
        self.assertIn(0,household)
        banks=[s['bank'] for s in w.societies]
        biomass=[g['biomass'] for g in w.groups]
        resources=deepcopy(w.resource_states)
        before=sum(w.people[pid].food for pid in household)
        allowance=w.operating_budgets[0]
        result=w.apply_migration(household,1,require_advantage=False)
        self.assertTrue(result['accepted'],result)
        self.assertEqual(result['food_cost'],1)
        self.assertEqual(sum(w.people[pid].food for pid in household),before-1)
        self.assertTrue(all(w.people[pid].group==1 for pid in household))
        self.assertEqual(w.people[9].group,0) # Other parent was not forced to move.
        self.assertEqual([s['bank'] for s in w.societies],banks)
        self.assertEqual([g['biomass'] for g in w.groups],biomass)
        self.assertEqual(w.resource_states,resources)
        self.assertEqual(w.operating_budgets[0],allowance-1)
        w._reconcile_personal_food();w.check()
        self.assertFalse(w.apply_migration(household,2,require_advantage=False)['accepted'])

    def test_actual_private_fallback_receipt_reduces_only_issuer_return(self):
        w,_=make_world();owner=w.claim_books[0].slots[0].beneficiary
        # Unit initial wealth concentration forces a real documented donor fallback.
        for p in w.living(group=0):
            if p.pid!=owner:
                amount=max(0,p.food-2);p.food-=amount;w.people[owner].food+=amount
        w.people[owner].food+=w.societies[0]['bank'];w.societies[0]['bank']=0
        w.check();w.step()
        costs=[e for e in w.mechanism_events if e['event']=='claimant_cost']
        self.assertEqual(sum(e['amount'] for e in costs if e['group']==0),4)
        gross=gross_owner_value(w.mechanism_events,horizon=1,group=0)
        self.assertEqual(owner_value(w.mechanism_events,horizon=1,group=0),gross-4)
        self.assertEqual(owner_value(w.mechanism_events,horizon=1,group=1),
                         gross_owner_value(w.mechanism_events,horizon=1,group=1))
        w.check()

    def test_parameters_reject_hidden_old_exit_or_unmodeled_private_income(self):
        with self.assertRaises(ValueError):MechanismConfig(global_birth_ceiling=0)
        with self.assertRaises(ValueError):MechanismConfig(liquidity_reserve=3)
        with self.assertRaises(ValueError):MechanismConfig(rebates=(1,2,3))
        for fee in (-1,True,F(1,2)):
            with self.assertRaises(ValueError):MechanismConfig(movement_fee_per_adult=fee)
        with self.assertRaises(ValueError):institutional_world(mechanism_config=MechanismConfig())


if __name__=='__main__':unittest.main()
