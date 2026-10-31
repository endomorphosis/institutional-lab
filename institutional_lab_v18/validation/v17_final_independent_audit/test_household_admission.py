"""Independent custody/admission units; explicit actions, not political exit runs."""
import unittest
from copy import deepcopy
from validation.v17_mechanisms.common_fixture import make_world

class HouseholdIndependentAudit(unittest.TestCase):
    def fixture(self):
        w,_=make_world(seed=0,probability=0,exit_enabled=True,horizon=1);w.step()
        for p in w.living():p.last_cooperated=True
        # Move existing private food to destination bank; no external subsidy.
        for site in (1,2):
            left=max(0,40-w.societies[site]['bank'])
            for p in sorted(w.living(group=site),key=lambda x:(-x.food,x.pid)):
                amount=min(max(0,p.food-3),left)
                p.food-=amount;w.societies[site]['bank']+=amount;left-=amount
                if amount:w._pflow(p.pid,'fixture_capital_transfer',debit=amount,group=site)
                if not left:break
            if left:raise RuntimeError('unit fixture lacks existing capital')
        w.check();return w
    def test_quote_pure_and_reserves_known_replacement_births(self):
        w=self.fixture();home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        payment,reason=w._migration_payment(home);self.assertIsNone(reason)
        before=deepcopy((w.people,w.resource_states,w.societies,w.groups))
        q=w.admission_quote(home,1,payment)
        self.assertEqual(before,(w.people,w.resource_states,w.societies,w.groups))
        self.assertTrue(q['accepted'],q)
        self.assertGreater(q['local_age_expiries'],0)
        self.assertGreaterEqual(q['birth_allowance'],4)
    def test_actual_single_move_cost_and_public_assets_stay(self):
        w=self.fixture();home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        before=w.inventory();public=deepcopy((w.groups,w.resource_states));food=w.people[home[0]].food
        claims=deepcopy(w.claim_books);budgets=list(w.operating_budgets);result=w.apply_migration(home,1,require_advantage=False)
        self.assertEqual(w.operating_budgets,[budgets[0]-1,*budgets[1:]])
        self.assertTrue(result['accepted'],result)
        self.assertEqual(w.inventory(),before-1);self.assertEqual(w.people[home[0]].food,food-1)
        self.assertEqual(public,(w.groups,w.resource_states));self.assertEqual(claims,w.claim_books)
        after=deepcopy(w.people);again=w.apply_migration(home,2,False)
        self.assertFalse(again['accepted']);self.assertIn(again['reason'],('already_moved_this_tick','household_membership'))
        self.assertEqual(after,w.people)
        w.check()
    def test_zero_movement_fee_does_not_create_food_or_waive_arrival(self):
        from dataclasses import replace
        w=self.fixture();home=next(h for h in w.households(0) if len(h)==1 and w.people[h[0]].food>=3)
        pid=home[0];surplus=w.people[pid].food-2;w.people[pid].food=2;w.societies[0]['bank']+=surplus
        self.assertEqual(w._migration_payment(home)[1],'moving_food')
        w.mechanism_config=replace(w.mechanism_config,movement_fee_per_adult=0)
        before=w.inventory();food=w.people[pid].food;budget=list(w.operating_budgets)
        result=w.apply_migration(home,1,require_advantage=False)
        self.assertTrue(result['accepted'],result);self.assertEqual(result['food_cost'],0)
        self.assertEqual(w.inventory(),before);self.assertEqual(w.people[pid].food,food)
        self.assertEqual(w.operating_budgets,budget)
        q=self.fixture();q.mechanism_config=replace(q.mechanism_config,movement_fee_per_adult=0)
        home2=next(h for h in q.households(0) if len(h)==1)
        q.societies[0]['bank']+=q.people[home2[0]].food;q.people[home2[0]].food=0
        self.assertEqual(q._migration_payment(home2)[1],'arrival_household_liquidity')

    def test_actual_guardian_child_move_preserves_other_parent_and_claims(self):
        w=self.fixture();home=next(h for h in w.households(0) if len(h)==2)
        guardian,child=home;other=next(pid for pid in w.people[child].parents if pid!=guardian)
        # Explicit unit-only funding from existing local bank, not new food.
        for pid,target in ((guardian,3),(child,2)):
            amount=max(0,target-w.people[pid].food)
            if amount:w._transfer_food(0,pid,amount,'fixture_arrival_liquidity')
        total=w.inventory();public=deepcopy((w.groups,w.resource_states));claims=deepcopy(w.claim_books)
        result=w.apply_migration(home,1,require_advantage=False)
        self.assertTrue(result['accepted'],result);self.assertEqual(result['food_cost'],1)
        self.assertEqual(w.people[guardian].group,1);self.assertEqual(w.people[child].group,1)
        self.assertEqual(w.people[other].group,0);self.assertEqual(w.inventory(),total-1)
        self.assertEqual(public,(w.groups,w.resource_states));self.assertEqual(claims,w.claim_books)
        w.check()

    def test_family_size_and_custody_no_forced_other_parent(self):
        w=self.fixture();members=sorted(w.living(group=0),key=lambda p:p.pid)
        adult=next(p for p in members if p.age>=4 and p.food>=3)
        other=next(p for p in members if p.age>=4 and p.pid>adult.pid)
        kids=[p for p in members if p.age<4][:2]
        for child in kids:child.parents=(adult.pid,other.pid)
        home=next(h for h in w.households(0) if h[0]==adult.pid)
        self.assertTrue(set(p.pid for p in kids).issubset(home));self.assertNotIn(other.pid,home)
        # Pure capacity check independent of movement scores/food adequacy.
        occupied=len(w.living(group=1));w.config=__import__('dataclasses').replace(w.config,group_capacity=occupied+2)
        self.assertEqual(w.admission_quote(home,1)['reason'],'capacity')
        allids=[pid for h in w.households(0) for pid in h];self.assertEqual(len(allids),len(set(allids)))

if __name__=='__main__':unittest.main()
