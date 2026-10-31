"""Neutral migration units only; no political, forecast-branch or holdout runs."""
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from types import SimpleNamespace
import unittest
from institutional_lab.household_migration import MigrationMixin
from institutional_lab.circular_recruitment import CircularRecruitmentWorld
from validation.v16_headroom.common_fixture import make_world

class Harness(MigrationMixin, CircularRecruitmentWorld):
    def _mevent(self,event,**fields): self.mechanism_events.append(dict(tick=self.tick,event=event,**fields))
    def _pflow(self,pid,kind,credit=0,debit=0,**fields): self.flows.append(dict(pid=pid,kind=kind,credit=credit,debit=debit,**fields))
    def governance_funded(self,site): return site not in self.unfunded_sites

def fixture():
    w,_=make_world(seed=0,probability=0);w.__class__=Harness
    w.config=replace(w.config,group_capacity=26)
    w.mechanism_config=SimpleNamespace(exit_enabled=True,admission_horizon=1,liquidity_reserve=4,global_birth_ceiling=72)
    w.mechanism_events=[];w.flows=[];w.observations=[];w.claim_books=[];w.executives=[None]*3;w.unfunded_sites=set()
    for p in w.living():p.last_cooperated=True
    return w

def abundant_bank(w,site,amount=50):
    s=w.societies[w.groups[site]['society']];left=max(0,amount-s['bank'])
    for p in sorted(w.living(group=site),key=lambda p:(-p.food,p.pid)):
        paid=min(max(0,p.food-3),left);p.food-=paid;s['bank']+=paid;left-=paid
        if not left:break
    if left:raise RuntimeError('test fixture insufficient actual food')
    w.check()

def score_rows(w,origin_acc=0,dest_acc=4):
    if w.tick == 0: w.step()  # One permitted seed0 neutral physical unit transition.
    w.observations=[dict(tick=1,pid=site*24+4,group=site,claimholder=False,executive=False,
        consumption=2,stock_change=acc,credits=2+acc,debits=2) for site,acc in enumerate((origin_acc,dest_acc,0))]

class MigrationUnits(unittest.TestCase):
    def test_unique_guardian_does_not_force_other_parent(self):
        w=fixture();p=w.living(group=0);child=p[0];child.parents=(p[8].pid,p[9].pid)
        homes=w.households(0)
        self.assertIn((p[8].pid,child.pid),homes);self.assertIn((p[9].pid,),homes)
        flattened=[pid for home in homes for pid in home];self.assertEqual(len(flattened),len(set(flattened)))
        child.parents=();self.assertNotIn(child.pid,[pid for home in w.households(0) for pid in home])

    def test_actual_paid_move_conserves_food_and_public_resources(self):
        w=fixture();abundant_bank(w,1);mover=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        before=w.inventory();out=w.outflows['migration'];public=deepcopy((w.groups,[s.report() for s in w.resource_states],[s['bank'] for s in w.societies]))
        food=w.people[mover[0]].food;result=w.apply_migration(mover,1,require_advantage=False)
        self.assertTrue(result['accepted'],result);self.assertEqual(w.people[mover[0]].group,1);self.assertEqual(w.people[mover[0]].food,food-1)
        self.assertEqual(w.outflows['migration']-out,1);self.assertEqual(w.inventory(),before-1)
        self.assertEqual(public,(w.groups,[s.report() for s in w.resource_states],[s['bank'] for s in w.societies]));self.assertEqual(w.flows[-1]['debit'],1)
        self.assertEqual(w.apply_migration(mover,2,False)['reason'],'already_moved_this_tick');w.check()

    def test_zero_fee_move_is_real_but_consumes_no_transport_food(self):
        w=fixture();w.mechanism_config.movement_fee_per_adult=0;abundant_bank(w,1)
        home=next(h for h in w.households(0) if len(h)==1)
        person=w.people[home[0]]
        # Conservative unit redistribution leaves exactly the required meal.
        w.societies[0]['bank']+=person.food-2;person.food=2
        initial=w.inventory();out=w.outflows['migration']
        result=w.apply_migration(home,1,False)
        self.assertTrue(result['accepted'],result);self.assertEqual(result['food_cost'],0)
        self.assertEqual(result['movement_fee_per_adult'],0)
        self.assertEqual(result['payment_sources'],[]);self.assertEqual(person.food,2)
        self.assertEqual(w.inventory(),initial);self.assertEqual(w.outflows['migration'],out)
        self.assertEqual(person.group,1);w.check()

    def test_zero_fee_does_not_waive_arrival_capacity_or_governance(self):
        w=fixture();w.mechanism_config.movement_fee_per_adult=0
        home=next(h for h in w.households(0) if len(h)==1)
        w.people[home[0]].food=1
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'arrival_household_liquidity')
        w.people[home[0]].food=2;w.config=replace(w.config,group_capacity=24)
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'admission:capacity')
        w.unfunded_sites.add(1)
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'governance_unfunded')

    def test_zero_fee_still_requires_strict_positive_observed_advantage(self):
        w=fixture();w.mechanism_config.movement_fee_per_adult=0
        score_rows(w,dest_acc=0);abundant_bank(w,1)
        home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=2)
        result=w.apply_migration(home,1)
        self.assertEqual(result['reason'],'no_strict_advantage')
        self.assertEqual(result['scores']['moving_threshold'],0)
        for row in w.observations:
            if row['group']==1:row['stock_change']=1;row['credits']=3
        result=w.apply_migration(home,1)
        self.assertTrue(result['accepted'],result);self.assertEqual(result['food_cost'],0)
        w.check()

    def test_movement_fee_rejects_negative_boolean_float_and_fraction(self):
        for fee in (-1,True,1.0,F(1,2)):
            w=fixture();w.mechanism_config.movement_fee_per_adult=fee
            home=next(h for h in w.households(0) if len(h)==1)
            with self.assertRaises(ValueError):w._migration_payment(home)
            with self.assertRaises(ValueError):w.admission_quote(home,1)
        # Explicit1 remains the existing one-food-per-adult rule.
        w=fixture();w.mechanism_config.movement_fee_per_adult=1
        home=next(h for h in w.households(0) if len(h)==1)
        sources,reason=w._migration_payment(home)
        self.assertIsNone(reason);self.assertEqual(sum(amount for _,amount in sources),1)

    def test_three_person_household_needs_three_seats_and_funded_admission(self):
        w=fixture();p=sorted(w.living(group=0),key=lambda p:p.pid)
        p[0].parents=(p[8].pid,p[9].pid);p[1].parents=(p[8].pid,p[9].pid);home=(p[8].pid,p[0].pid,p[1].pid);abundant_bank(w,1)
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'admission:capacity')
        resident=next(q for q in w.living(group=1,adult=True) if q.pid not in {pid for child in w.living(group=1) for pid in child.parents})
        abundant_bank(w,2)
        self.assertTrue(w.apply_migration((resident.pid,),2,False)['accepted'])
        result=w.apply_migration(home,1,False);self.assertTrue(result['accepted'],result)
        self.assertEqual(len(w.living(group=1)),26);self.assertEqual(w.people[p[9].pid].group,0)
        self.assertEqual(result['food_cost'],1);self.assertEqual(set(result['portable_food_after']),set(home));w.check()

    def test_spare_seats_do_not_supply_opening_liquidity(self):
        w=fixture();mover=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        bank=w.societies[1]['bank'];w.societies[1]['bank']=0;w.people[w.living(group=1)[0].pid].food+=bank
        before=deepcopy((w.people,w.outflows,w.resource_states));result=w.apply_migration(mover,1,False)
        self.assertEqual(result['reason'],'admission:opening_liquidity');self.assertEqual(before,(w.people,w.outflows,w.resource_states))
        self.assertTrue(result['admission']['projected_food_not_usable_now'])

    def test_household_arrival_liquidity_and_movement_cost_are_distinct(self):
        w=fixture();p=w.living(group=0);home=(p[8].pid,p[0].pid);p[8].food=4;p[0].food=0
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'arrival_household_liquidity');self.assertEqual(p[8].food,4)
        p[8].food=2;p[0].food=2;self.assertEqual(w.apply_migration(home,1,False)['reason'],'moving_food')

    def test_scores_use_receipt_stock_changes_not_roster_or_total_food(self):
        w=fixture();score_rows(w);category=(False,False)
        self.assertEqual(w.migration_score(0,category)['score'],F(2));self.assertEqual(w.migration_score(1,category)['score'],F(3))
        w.people[w.living(group=1)[0].pid].food+=1000
        self.assertEqual(w.migration_score(1,category)['score'],F(3));self.assertIsNone(w.migration_score(1,(True,False)))

    def test_strict_advantage_and_class_missing_reject(self):
        w=fixture();score_rows(w);abundant_bank(w,1);mover=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        self.assertTrue(w.apply_migration(mover,1)['accepted'])
        w=fixture();score_rows(w,dest_acc=0);abundant_bank(w,1);mover=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        self.assertEqual(w.apply_migration(mover,1)['reason'],'no_strict_advantage');w.observations=[r for r in w.observations if r['group']!=1]
        self.assertEqual(w.apply_migration(mover,1)['reason'],'no_comparable_observations')

    def test_each_member_uses_its_own_observed_class(self):
        w=fixture();abundant_bank(w,1);score_rows(w);p=w.living(group=0);home=(p[8].pid,p[0].pid)
        w.claim_books=[SimpleNamespace(slots=[SimpleNamespace(beneficiary=p[8].pid)])]
        result=w.apply_migration(home,1);self.assertEqual(result['reason'],'no_comparable_observations');self.assertEqual(result['unmatched_pid'],p[8].pid)

    def test_unfunded_governance_and_external_barrier_turn_service_off(self):
        w=fixture();home=w.households(0)[0];w.unfunded_sites.add(1)
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'governance_unfunded');w.mechanism_config.exit_enabled=False
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'exit_prohibited')

    def test_admission_old_snapshot_and_current_state_are_not_mutated(self):
        w=fixture();abundant_bank(w,1);home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3);sources,_=w._migration_payment(home)
        before=deepcopy((w.people,w.resource_states,w.outflows,w.groups,w.societies));quote=w.admission_quote(home,1,sources)
        self.assertTrue(quote['accepted'],quote);self.assertEqual(before,(w.people,w.resource_states,w.outflows,w.groups,w.societies))
        state=w.resource_states[1];state.scrap+=state.refined;state.refined=F(0)
        self.assertEqual(w.admission_quote(home,1,sources)['reason'],'industry:stock:refined')

    def test_known_age_expiry_reserves_birth_cash_without_meal_or_estate_credit(self):
        w=fixture();abundant_bank(w,1)
        home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3
                  and w.people[h[0]].age < w.config.maximum_age-1)
        quote=w.admission_quote(home,1)
        self.assertTrue(quote['accepted'],quote)
        self.assertEqual(quote['global_age_expiries'],3)
        self.assertEqual(quote['local_age_expiries'],1)
        self.assertEqual(quote['birth_slots'],2)
        self.assertEqual(quote['birth_allowance'],8)
        bank=quote['opening_bank'];meal=quote['meal_shortfall']
        for person in w.living():
            if person.age >= w.config.maximum_age-1:person.age=w.config.maximum_age-2
        no_expiry=w.admission_quote(home,1)
        self.assertEqual(no_expiry['birth_allowance'],0)
        self.assertEqual(no_expiry['opening_bank'],bank)
        self.assertEqual(no_expiry['meal_shortfall'],meal)

    def test_admission_rejects_fabricated_payment_quote(self):
        w=fixture();home=next(h for h in w.households(0) if len(h)==1)
        for payment in (((home[0],-1),), (), ((999,1),), ((home[0],True),)):
            self.assertEqual(w.admission_quote(home,1,payment)['reason'],'invalid_payment_quote')

    def test_phase_freezes_observations_and_custody_no_duplicate_moves(self):
        w=fixture();score_rows(w);abundant_bank(w,1);rng=w.rng.getstate();rrng=w.reproductive_rng.getstate();w._migration_phase()
        moved=[pid for e in w.mechanism_events if e['event']=='migration_committed' for pid in e['household']]
        self.assertEqual(len(moved),len(set(moved)));self.assertEqual(w.rng.getstate(),rng);self.assertEqual(w.reproductive_rng.getstate(),rrng)
        original=w.migration_score(1,(False,False));w.observations.append(dict(tick=1,pid=999,group=1,claimholder=False,executive=False,consumption=0,stock_change=-10000,credits=0,debits=10000))
        self.assertEqual(w.migration_score(1,(False,False)),original)
        w._migration_phase()
        moved_twice=[pid for e in w.mechanism_events if e['event']=='migration_committed' for pid in e['household']]
        self.assertEqual(len(moved_twice),len(set(moved_twice)));w.check()

if __name__=='__main__':unittest.main()
