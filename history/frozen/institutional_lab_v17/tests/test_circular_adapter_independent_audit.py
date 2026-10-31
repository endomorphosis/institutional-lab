"""Independent whole-person integration checks, distinct from recurrence witness."""
import unittest
from copy import deepcopy
from dataclasses import replace
from institutional_lab.circular_resources import *
from institutional_lab.circular_recruitment import *
from institutional_lab.viable_invasion_experiments import state_digest

class IndependentAdapterAudit(unittest.TestCase):
    def test_disabled_factory_complete_state_and_rng_parity(self):
        for seed in (731,732):
            a=RecruitmentWorld(seed);b=recruitment_world(seed,circular_enabled=False)
            self.assertIs(type(b),RecruitmentWorld)
            for _ in range(8):
                self.assertEqual(state_digest(a),state_digest(b));a.step();b.step()

    def test_incapable_workers_have_zero_forecast(self):
        w=CircularRecruitmentWorld(731)
        for p in w.living(adult=True):p.hunger=2
        for gi in range(len(w.groups)):
            self.assertEqual(w.resource_forecast(gi,3)['harvest'],0)

    def test_actual_industry_worker_cannot_harvest(self):
        c=RecruitmentConfig(conflict_enabled=False)
        t=ResourceTechnology()
        w=CircularRecruitmentWorld(731,config=c,technology=t)
        worker=w.living(group=0,adult=True)[0].pid
        w.resource_controller=lambda _:TickPlan(sites=(SitePlan(0,ResourcePlan((ResourceOrder('mine'),)),workers=(worker,)),))
        w.step()
        self.assertEqual(w.resource_states[0].extracted,1)
        self.assertIn(worker,w.circular_reserved)
        self.assertFalse(any(e.get('event')=='harvest' and e.get('pid')==worker for e in w.reproductive_events))
        w.check()

    def test_private_owner_access_and_abandoned_mass(self):
        w=CircularRecruitmentWorld(731)
        owner=w.living(group=0,adult=True)[0].pid
        w.resource_states[0]=ResourceState(equipment=[Equipment(0,owner=owner,built=0,expires=4)])
        for s in w.resource_states:begin_tick(s,w.technology,1)
        base=SitePlan(0,ResourcePlan((ResourceOrder('operate',equipment_id=0),)))
        self.assertEqual(w._quote_tick(TickPlan(sites=(base,)))[0],'equipment_access')
        self.assertIsNone(w._quote_tick(TickPlan(sites=(replace(base,authorizers=(owner,)),)))[0])
        w.people[owner].alive=False
        self.assertEqual(w._quote_tick(TickPlan(sites=(replace(base,authorizers=(owner,)),)))[0],'invalid_authorizer')
        self.assertEqual(w.resource_states[0].initial_mass,1)
        self.assertEqual(len(w.resource_states[0].equipment),1)

    def test_same_worker_twice_rejects_entire_plan(self):
        w=CircularRecruitmentWorld(731);worker=w.living(group=0,adult=True)[0].pid
        for s in w.resource_states:begin_tick(s,w.technology,1)
        before=[deepcopy(vars(s)) for s in w.resource_states]
        plan=TickPlan(sites=(SitePlan(0,ResourcePlan((ResourceOrder('mine'),)),workers=(worker,worker)),))
        self.assertEqual(w._quote_tick(plan)[0],'industrial_labor')
        self.assertEqual([vars(s) for s in w.resource_states],before)

    def test_two_sites_cannot_double_spend_same_bank(self):
        t=ResourceTechnology(recipes={op:Recipe(energy=0,labor=0,food=1,capacity=10) for op in OPS})
        w=CircularRecruitmentWorld(731,technology=t)
        w.societies[0]['bank']=1
        sites=[i for i,g in enumerate(w.groups) if g['society']==0]
        self.assertGreaterEqual(len(sites),2)
        for s in w.resource_states:begin_tick(s,t,1)
        plan=TickPlan(sites=tuple(SitePlan(i,ResourcePlan((ResourceOrder('mine'),)),food_sources=((None,1),)) for i in sites[:2]))
        before=[deepcopy(vars(s)) for s in w.resource_states]
        self.assertEqual(w._quote_tick(plan)[0],'bank_food')
        self.assertEqual([vars(s) for s in w.resource_states],before)

if __name__=='__main__':unittest.main()
