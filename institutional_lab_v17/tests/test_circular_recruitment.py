"""Integrated adapter controls, not a demographic sustainability certificate."""
import json
import pickle
import unittest
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from institutional_lab.circular_resources import (ResourceState,ResourceTechnology,
    ResourceOrder as Order,ResourcePlan,Equipment,Recipe,OPS)
from institutional_lab.circular_recruitment import (CircularRecruitmentWorld,
    recruitment_world,SitePlan,TickPlan,CareAssignment)
from institutional_lab.recruitment_ecology import RecruitmentWorld,RecruitmentConfig


def config(**kwargs):
    values=dict(conflict_enabled=False,resistance_enabled=False,social_genetics_enabled=False,
        resource_planning_enabled=False,exit_probability=0,institutional_learning=0,
        monitoring_cost=0,genetic_strength=1,fertility_probability_low=0,
        fertility_probability_high=0,bond_maintenance_cost=0,initial_minerals=4)
    values.update(kwargs)
    return RecruitmentConfig(**values)


def make_world(technology=None,states=None,controller=None,**kwargs):
    return CircularRecruitmentWorld(seed=3,config=config(**kwargs),technology=technology,
        resource_states=states,resource_controller=controller,
        initial_override={'gene':1,'culture':'C'})


class CircularIntegrationTests(unittest.TestCase):
    def test_disabled_complete_state_rng_parity(self):
        a=RecruitmentWorld(seed=7,config=config())
        b=recruitment_world(seed=7,config=config(),circular_enabled=False)
        self.assertIs(type(b),RecruitmentWorld)
        for _ in range(8):
            self.assertEqual(pickle.dumps(a.__dict__),pickle.dumps(b.__dict__))
            self.assertEqual(a.report(),b.report()); a.step();b.step()

    def test_enabled_no_hidden_worker_or_food(self):
        w=make_world();before=[s.virgin for s in w.resource_states]
        w.step(); self.assertEqual(before,[s.virgin for s in w.resource_states])
        self.assertEqual(w.outflows['circular_process'],0)
        self.assertEqual(w.report()['mineral_ledger']['schema'],'replaced_by_circular_material_ledger')
        json.dumps(w.report())

    def test_actual_industry_displaces_harvest(self):
        w=make_world()
        pid=w.living(group=0,adult=True)[0].pid
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('mine'),)),(pid,)),))
        w.step()
        self.assertNotIn(pid,w._worked_this_tick)
        self.assertIn(pid,w.circular_reserved)
        self.assertEqual(w.resource_states[0].virgin,3)
        self.assertEqual(w.resource_states[0].extracted,1)
        w.check()

    def test_hunger_two_no_forecast_or_industry(self):
        w=make_world()
        for p in w.living(group=0,adult=True):p.hunger=2
        self.assertEqual(w.resource_forecast(0,3)['harvest'],0)
        pid=w.living(group=0,adult=True)[0].pid
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('mine'),)),(pid,)),))
        w.step();self.assertEqual(w.resource_states[0].virgin,4)
        self.assertEqual(w.circular_events[0]['reason'],'industrial_labor')

    def test_energy_rejection_does_not_reserve_worker(self):
        w=make_world(technology=ResourceTechnology(delivered_energy=0))
        pid=w.living(group=0,adult=True)[0].pid
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('mine'),)),(pid,)),))
        w.step();self.assertEqual(w.resource_states[0].virgin,4)
        self.assertIn(pid,w._worked_this_tick); self.assertNotIn(pid,w.circular_reserved)

    def test_atomic_shared_food_overcommit(self):
        recipes={op:Recipe(food=1) for op in OPS}
        w=make_world(technology=ResourceTechnology(recipes=recipes))
        # Two groups in one society, each requesting the same one-unit bank.
        groups=[i for i,g in enumerate(w.groups) if g['society']==0]
        self.assertGreaterEqual(len(groups),2)
        w.societies[0]['bank']=1;w.groups[0]['biomass']-=1
        sites=[]
        for gi in groups[:2]:
            pid=w.living(group=gi,adult=True)[0].pid
            sites.append(SitePlan(gi,ResourcePlan((Order('mine'),)),(pid,),((None,1),)))
        w.resource_controller=lambda world:TickPlan(tuple(sites))
        w.step()
        self.assertEqual(w.circular_events[0]['reason'],'bank_food')
        self.assertEqual(w.outflows['circular_process'],0)
        self.assertTrue(all(s.virgin==4 for s in w.resource_states))

    def test_paid_finite_public_machine_service(self):
        w=make_world()
        states=[ResourceState(equipment=[Equipment(0,built=0,expires=4)]) for _ in w.groups]
        w=make_world(states=states)
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('operate',equipment_id=0),))),))
        w.step()
        self.assertEqual(sum(w.circular_bonus.values()),1)
        self.assertEqual(w.resource_states[0].cumulative_used,1)
        harvest=[e for e in w.reproductive_events if e['event']=='harvest' and e['group']==0]
        self.assertEqual(sum(e['request']-4 for e in harvest),1)

    def test_private_machine_no_unauthorized_collection(self):
        w=make_world();pid=w.living(group=0,adult=True)[0].pid
        states=[ResourceState(equipment=[Equipment(0,owner=pid)])]+[ResourceState() for _ in w.groups[1:]]
        w=make_world(states=states)
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('retire',equipment_id=0),)),(pid,)),))
        w.step();self.assertEqual(w.circular_events[0]['reason'],'equipment_access')
        self.assertEqual(len(w.resource_states[0].equipment),1)

    def test_last_use_collection_does_not_lose_access_snapshot(self):
        recipes={op:Recipe(labor=0 if op=='operate' else 1) for op in OPS}
        w=make_world();pid=w.living(group=0,adult=True)[0].pid
        states=[ResourceState(equipment=[Equipment(0,expires=1)])]+[ResourceState() for _ in w.groups[1:]]
        w=make_world(states=states,technology=ResourceTechnology(recipes=recipes))
        orders=(Order('operate',equipment_id=0),Order('retire',equipment_id=0))
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan(orders),(pid,)),))
        w.step();self.assertEqual(sum(w.circular_bonus.values()),1)
        self.assertEqual(w.resource_states[0].scrap,1)
        self.assertEqual(w.resource_states[0].equipment,[])

    def test_empty_care_rejects_without_idle_worker_reservation(self):
        w=make_world()
        parent=w.living(group=0,adult=True)[0].pid
        # A valid industrial order in the same plan must also remain uncommitted.
        worker=w.living(group=0,adult=True)[1].pid
        w.resource_controller=lambda world:TickPlan(
            (SitePlan(0,ResourcePlan((Order('mine'),)),(worker,)),),
            (CareAssignment(parent,()),))
        before=w.resource_states[0].virgin
        w.step()
        self.assertEqual(w.circular_events[0]['reason'],'empty_care')
        self.assertEqual(w.circular_reserved,set())
        self.assertEqual(w.circular_care,())
        self.assertEqual(w.resource_states[0].virgin,before)
        self.assertIn(parent,w._worked_this_tick)
        self.assertIn(worker,w._worked_this_tick)
        w.check()

    def test_actual_birth_caregiver_displaces_harvest(self):
        w=make_world(fertility_probability_low=1,fertility_probability_high=1,investment_endowment=0)
        w.step()
        child=next(p for p in w.living() if p.age==0)
        parent=child.parents[0]
        w.resource_controller=lambda world:TickPlan(care=(CareAssignment(parent,(child.pid,)),))
        w.step()
        self.assertIn(parent,w.circular_reserved)
        self.assertNotIn(parent,w._worked_this_tick)
        w.check()

    def test_same_adult_cannot_do_care_and_industry(self):
        w=make_world(fertility_probability_low=1,fertility_probability_high=1,investment_endowment=0)
        w.step();child=next(p for p in w.living() if p.age==0);parent=child.parents[0]
        gi=w.people[parent].group;before=w.resource_states[gi].virgin
        w.resource_controller=lambda world:TickPlan(
            (SitePlan(gi,ResourcePlan((Order('mine'),)),(parent,)),),
            (CareAssignment(parent,(child.pid,)),))
        w.step()
        self.assertEqual(w.circular_events[-1]['reason'],'industrial_labor')
        self.assertEqual(w.resource_states[gi].virgin,before)
        self.assertEqual(w.circular_reserved,set())

    def test_process_food_is_real_separate_outflow(self):
        recipes={op:Recipe(food=1) for op in OPS}
        w=make_world(technology=ResourceTechnology(recipes=recipes))
        pid=w.living(group=0,adult=True)[0].pid
        w.societies[0]['bank']+=1;w.groups[0]['biomass']-=1
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('mine'),)),(pid,),((None,1),)),))
        w.step();self.assertEqual(w.outflows['circular_process'],1);w.check()

    def test_fractional_material_report_not_rounded(self):
        w=make_world(technology=ResourceTechnology(refine_yield=F(2,3)))
        states=[ResourceState(extracted=1)]+[ResourceState() for _ in w.groups[1:]]
        w=make_world(states=states,technology=ResourceTechnology(refine_yield=F(2,3)))
        pid=w.living(group=0,adult=True)[0].pid
        w.resource_controller=lambda world:TickPlan((SitePlan(0,ResourcePlan((Order('refine'),)),(pid,)),))
        w.step();self.assertEqual(w.resource_states[0].refined,F(2,3))
        encoded=json.dumps(w.report());self.assertIn('2/3',encoded);self.assertIn('1/3',encoded)
        w.check()


if __name__=='__main__':unittest.main()
