"""Unit contracts only: funded overhead, not political or holdout evidence."""
import json
import pickle
import unittest
from fractions import Fraction

from institutional_lab.circular_recruitment import (
    CircularRecruitmentWorld, GovernanceAssignment, TickPlan, SitePlan, CareAssignment,
    recruitment_world,
)
from institutional_lab.circular_resources import ResourcePlan, ResourceOrder, begin_tick, end_tick
from institutional_lab.recruitment_ecology import RecruitmentConfig


def world(enabled=True):
    config = RecruitmentConfig(
        groups_per_society=1, founders_per_group=8, group_capacity=8,
        conflict_enabled=False, resistance_enabled=False, social_genetics_enabled=False,
        resource_planning_enabled=False, exit_probability=0, institutional_learning=0,
        monitoring_cost=0, fertility_probability_low=0, fertility_probability_high=0,
        bond_maintenance_cost=0, initial_minerals=4,
    )
    return CircularRecruitmentWorld(seed=0, config=config, governance_enabled=enabled,
        initial_override={'gene': 1, 'culture': 'C'})


def bank_transfer(w, amount, group=0):
    p = w.living(group=group, adult=True)[0]
    p.food -= amount
    w.societies[p.society]['bank'] += amount


class FundedGovernanceTests(unittest.TestCase):
    def test_opt_in_only_and_historical_disabled_has_no_state(self):
        w = world(False)
        self.assertNotIn('governance_enabled', w.__dict__)
        self.assertNotIn('governance_activity', w.outflows)
        self.assertNotIn('governance_ledger', w.report())
        pid = w.living(group=0, adult=True)[0].pid
        self.assertEqual(w._quote_tick(TickPlan(governance=(GovernanceAssignment(0, (pid,)),)))[0], 'governance_disabled')
        with self.assertRaises(ValueError):
            recruitment_world(circular_enabled=False, governance_enabled=True)
        with self.assertRaises(ValueError):
            CircularRecruitmentWorld(governance_enabled=1)

    def test_governance_shift_displaces_harvest_and_consumes_only_extra_food(self):
        w = world()
        pid = w.living(group=0, adult=True)[0].pid
        bank_transfer(w, 2)
        w.resource_controller = lambda _: TickPlan(governance=(GovernanceAssignment(0, (pid,), 2, ((None, 2),)),))
        w.step()
        self.assertIn(pid, w.circular_reserved)
        self.assertNotIn(pid, w._worked_this_tick)
        self.assertNotIn(pid, w.circular_bonus)
        self.assertEqual(w.outflows['governance_activity'], 2)
        self.assertEqual(w.outflows['circular_process'], 0)
        self.assertEqual(w.outflows['maintenance'], 2 * 24)
        ledger = w.report()['governance_ledger']
        self.assertEqual(ledger['funded_worker_shifts'], 1)
        self.assertEqual(ledger['activity_food_consumed'], 2)
        self.assertEqual(ledger['direct_energy_consumed'], 0)
        self.assertEqual(ledger['direct_material_consumed'], 0)
        receipt = next(e for e in w.circular_events if e['event'] == 'governance_committed')
        self.assertEqual(receipt['food_sources'], [(None, 2)])
        json.dumps(w.report())
        w.check()

    def test_duplicate_governance_and_industry_reject_atomically(self):
        w = world(); pid = w.living(group=0, adult=True)[0].pid
        bank_transfer(w, 2)
        w.resource_controller = lambda _: TickPlan(
            sites=(SitePlan(0, ResourcePlan((ResourceOrder('mine'),)), (pid,)),),
            governance=(GovernanceAssignment(0, (pid,), 2, ((None, 2),)),))
        w.step()
        self.assertEqual(next(e['reason'] for e in w.circular_events if e['event']=='plan_rejected'), 'industrial_labor')
        self.assertEqual(w.circular_reserved, set())
        self.assertEqual(w.resource_states[0].virgin, 4)
        self.assertEqual(w.outflows['governance_activity'], 0)
        self.assertIn(pid, w._worked_this_tick)

    def test_care_overlap_duplicate_worker_and_nonlocal_worker_reject(self):
        w = world(); people = w.living(group=0, adult=True)
        parent, child = people[:2]; child.age=0; child.parents=(parent.pid, people[2].pid)
        plan=TickPlan(care=(CareAssignment(parent.pid, (child.pid,)),),
            governance=(GovernanceAssignment(0, (parent.pid,)),))
        self.assertEqual(w._quote_tick(plan)[0], 'governance_labor')
        for workers in ((parent.pid,parent.pid), (w.living(group=1,adult=True)[0].pid,), (True,)):
            self.assertEqual(w._quote_tick(TickPlan(governance=(GovernanceAssignment(0,workers),)))[0], 'governance_labor')
        self.assertEqual(w._quote_tick(TickPlan(governance=(GovernanceAssignment(0,()),)))[0], 'empty_governance')

    def test_incapable_dead_minor_displaced_excluded_cannot_govern(self):
        for reason in ('hunger','dead','minor','displaced','excluded'):
            w=world(); p=w.living(group=0,adult=True)[0]
            if reason=='hunger': p.hunger=2
            elif reason=='dead': p.alive=False
            elif reason=='minor': p.age=0
            elif reason=='displaced': w._displaced.add(p.pid)
            else: w._harvest_excluded.add(p.pid)
            self.assertEqual(w._quote_tick(TickPlan(governance=(GovernanceAssignment(0,(p.pid,)),)))[0], 'governance_labor')

    def test_private_above_meal_funding_shared_with_industry(self):
        from institutional_lab.circular_resources import Recipe, ResourceTechnology, OPS
        w=world(); workers=w.living(group=0,adult=True)[:2]; payer=workers[0]
        # Both individually affordable requests jointly leave less than the meal.
        w.technology=ResourceTechnology(recipes={op:Recipe(food=2) for op in OPS})
        payer.food=5  # Pure preflight test; never commits or claims a ledger run.
        w.tick=1
        for state in w.resource_states: begin_tick(state,w.technology,w.tick)
        plan=TickPlan(sites=(SitePlan(0,ResourcePlan((ResourceOrder('mine'),)),(workers[1].pid,),((payer.pid,2),)),),
            governance=(GovernanceAssignment(0,(workers[0].pid,),2,((payer.pid,2),)),))
        before=repr(w.__dict__)
        self.assertEqual(w._quote_tick(plan)[0], 'private_food')
        self.assertEqual(repr(w.__dict__),before)
        for state in w.resource_states: end_tick(state,w.technology)

    def test_insufficient_bank_rejects_care_and_governance_without_charge(self):
        w=world(); people=w.living(group=0,adult=True)
        parent,child,governor=people[:3]; child.age=0;child.parents=(parent.pid,people[3].pid)
        w.resource_controller=lambda _:TickPlan(care=(CareAssignment(parent.pid,(child.pid,)),),
            governance=(GovernanceAssignment(0,(governor.pid,),2,((None,2),)),))
        w.step()
        self.assertEqual(w.circular_care,())
        self.assertEqual(w.governance_assignments,())
        self.assertEqual(w.outflows['governance_activity'],0)
        self.assertEqual(next(e['reason'] for e in w.circular_events if e['event']=='plan_rejected'),'bank_food')

    def test_invalid_food_and_exact_funding(self):
        w=world();pid=w.living(group=0,adult=True)[0].pid
        for value in (-1, True, Fraction(1,2)):
            self.assertEqual(w._quote_tick(TickPlan(governance=(GovernanceAssignment(0,(pid,),value),)))[0], 'invalid_governance_food')
        self.assertEqual(w._quote_tick(TickPlan(governance=(GovernanceAssignment(0,(pid,),2,((None,1),)),)))[0], 'exact_governance_food_funding_required')

    def test_empty_governance_preserves_rng_and_physics(self):
        a=world(False); b=world(True)
        for _ in range(8):
            a.step();b.step()
            self.assertEqual(a.rng.getstate(),b.rng.getstate())
            self.assertEqual(a.reproductive_rng.getstate(),b.reproductive_rng.getstate())
            self.assertEqual(a.people,b.people)
            self.assertEqual(a.groups,b.groups)
            self.assertEqual(a.societies,b.societies)
            self.assertEqual(a.resource_states,b.resource_states)
            self.assertEqual(a.reproductive_events,b.reproductive_events)
            self.assertEqual(a.outflows,{k:v for k,v in b.outflows.items() if k!='governance_activity'})
            b.check()


if __name__=='__main__': unittest.main()
