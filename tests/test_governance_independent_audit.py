"""Independent additive-governance audit; development seed0 only."""
import importlib.util,sys,random,unittest
from collections.abc import Mapping
from dataclasses import fields,is_dataclass
from fractions import Fraction
from functools import partial
from pathlib import Path
from unittest.mock import patch
from institutional_lab import circular_recruitment as new
from institutional_lab.circular_resources import ResourcePlan,ResourceOrder,begin_tick
from validation.v14_controls import coupled_control as control


def canonical(x):
    if isinstance(x,random.Random):return ('rng',x.getstate(),dict(x.__dict__))
    if is_dataclass(x):return (type(x).__qualname__,tuple((f.name,canonical(getattr(x,f.name))) for f in fields(x)))
    if isinstance(x,Mapping):return (type(x).__name__,tuple((canonical(k),canonical(v)) for k,v in x.items()))
    if isinstance(x,(list,tuple)):return (type(x).__name__,tuple(canonical(v) for v in x))
    if isinstance(x,(set,frozenset)):return (type(x).__name__,tuple(sorted((canonical(v) for v in x),key=repr)))
    if callable(x):return ('function',x.__module__,x.__qualname__)
    return x

def fixture(enabled=True):
    with patch.object(control,'CircularRecruitmentWorld',partial(new.CircularRecruitmentWorld,governance_enabled=enabled)):
        w,_=control.make_world(1,2)
    return w

def open_tick(w):
    w.tick=1
    for s in w.resource_states:begin_tick(s,w.technology,1)

def gov(worker=4,food=2,source=4,group=0):
    return new.GovernanceAssignment(group,(worker,),food,((source,food),))

def build(worker=5,source=4,group=0,quantity=1):
    return new.SitePlan(group,ResourcePlan((ResourceOrder('build',quantity),)),(worker,),((source,2*quantity),))

class IndependentGovernanceAudit(unittest.TestCase):
    def test_governance_and_industry_cannot_double_spend_private_meal_buffer(self):
        w=fixture();self.assertEqual(w.people[4].food,4);open_tick(w)
        plan=new.TickPlan((build(),),governance=(gov(),))
        before=canonical(w.__dict__)
        self.assertEqual(w._quote_tick(plan)[0],'private_food')
        self.assertEqual(canonical(w.__dict__),before)
    def test_same_bank_claims_aggregate_before_payment(self):
        w=fixture();w.societies[0]['bank']-=1;w.initial_inventory-=1;open_tick(w)
        plan=new.TickPlan((build(source=None),),governance=(gov(source=None),))
        before=canonical(w.__dict__)
        self.assertEqual(w._quote_tick(plan)[0],'bank_food')
        self.assertEqual(canonical(w.__dict__),before)
    def test_costs_real_meals_not_double_charged_and_governor_cannot_harvest(self):
        w=fixture();plan=new.TickPlan((build(source=None),),governance=(gov(source=None),))
        w.resource_controller=lambda _:plan
        initial=w.inventory();w.step();w.check()
        self.assertEqual(w.outflows['governance_activity'],2)
        self.assertEqual(w.outflows['circular_process'],2)
        self.assertEqual(w.outflows['maintenance'],144)
        self.assertEqual(w.inventory()+sum(w.outflows.values()),initial+w.growth_total)
        workers={e['pid'] for e in w.reproductive_events if e['event']=='harvest'}
        self.assertFalse(workers.intersection({4,5}))
        self.assertEqual(w.resource_states[0].cumulative_used,1)
        receipt=[e for e in w.circular_events if e['event']=='governance_committed'][0]
        self.assertEqual((receipt['direct_energy'],receipt['direct_material']),(0,0))
    def test_late_site_rejection_spends_no_governance_or_industry(self):
        w=fixture();before=[canonical(s.equipment) for s in w.resource_states]
        plan=new.TickPlan((build(source=None),build(worker=53,source=None,group=2,quantity=2)),governance=(gov(source=None),))
        w.resource_controller=lambda _:plan;w.step();w.check()
        self.assertEqual(w.outflows['governance_activity'],0);self.assertEqual(w.outflows['circular_process'],0)
        self.assertFalse(w.circular_reserved);self.assertEqual(w.governance_assignments,())
        self.assertEqual(before,[canonical(s.equipment) for s in w.resource_states])
        self.assertTrue(all(s.cumulative_used==0 for s in w.resource_states))
        self.assertFalse(any(e['event']=='governance_committed' for e in w.circular_events))
    def test_worker_exclusion_and_eligibility(self):
        cases=[new.TickPlan((build(worker=4,source=None),),governance=(gov(source=None),)),
               new.TickPlan(care=(new.CareAssignment(8,(0,)),),governance=(gov(worker=8,source=None),)),
               new.TickPlan(governance=(new.GovernanceAssignment(0,(4,4)),)),
               new.TickPlan(governance=(gov(worker=0,source=None),)),
               new.TickPlan(governance=(gov(worker=28,source=None),)),
               new.TickPlan(governance=(new.GovernanceAssignment(0,()),))]
        for plan in cases:
            with self.subTest(plan=plan):
                w=fixture();open_tick(w);self.assertIsNotNone(w._quote_tick(plan)[0])
        w=fixture();w.people[4].hunger=2;open_tick(w)
        self.assertEqual(w._quote_tick(new.TickPlan(governance=(gov(source=None),)))[0],'governance_labor')
    def test_disabled_api_rejects_governance_without_extra_instance_state(self):
        w=fixture(False);self.assertNotIn('governance_enabled',vars(w));self.assertNotIn('governance_activity',w.outflows)
        open_tick(w)
        self.assertEqual(w._quote_tick(new.TickPlan(governance=(gov(source=None),)))[0],'governance_disabled')
    def test_actual_v14_full_state_rng_report_parity_120_ticks(self):
        oldpath=Path(__file__).resolve().parents[1]/'history/frozen/institutional_lab_v14/institutional_lab/circular_recruitment.py'
        name='institutional_lab._independent_v14_circular'
        spec=importlib.util.spec_from_file_location(name,oldpath);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;spec.loader.exec_module(old)
        with patch.object(control,'CircularRecruitmentWorld',old.CircularRecruitmentWorld):legacy,_=control.make_world(1,2)
        current=fixture(False)
        def shared_controller(w):
            p=control.controller(w)
            if isinstance(w,old.CircularRecruitmentWorld):
                return old.TickPlan(tuple(old.SitePlan(s.group,s.resources,s.workers,s.food_sources,s.authorizers) for s in p.sites),tuple(old.CareAssignment(c.caregiver,c.children) for c in p.care))
            return p
        legacy.resource_controller=current.resource_controller=shared_controller
        self.assertEqual(canonical(legacy.__dict__),canonical(current.__dict__))
        for _ in range(120):
            legacy.step();current.step()
            self.assertEqual(canonical(legacy.__dict__),canonical(current.__dict__))
        before=canonical(current.__dict__)
        self.assertEqual(legacy.report(),current.report())
        self.assertEqual(canonical(current.__dict__),before)

if __name__=='__main__':unittest.main()
