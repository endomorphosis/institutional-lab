"""Independent audit fixtures; no engine implementation is changed here."""
import unittest
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from itertools import permutations
from institutional_lab.circular_resources import (OPS, Recipe, ResourceTechnology, Equipment,
    ResourceState, ResourceOrder as O, ResourcePlan as P, begin_tick, end_tick,
    commit_plan, quote_plan, check_ledgers)

def tech(**kwargs):
    recipes={op:Recipe(energy=1,labor=1,food=1,capacity=100) for op in OPS}
    return ResourceTechnology(recipes=recipes,delivered_energy=100,**kwargs)

class IndependentCircularAudit(unittest.TestCase):
    def test_fractional_yields_nonunit_mass_and_explicit_residues(self):
        t=tech(equipment_mass=3,refine_yield=F(2,3),recycle_yield=F(1,4),collection_yield=F(1,2),loss_to_inaccessible=F(1,3))
        s=ResourceState(extracted=3,refined=3,scrap=4,equipment=[Equipment(0,mass=3,built=-4,expires=1)])
        begin_tick(s,t,1)
        tr=commit_plan(s,P((O('refine',3),O('recycle',4),O('build'),O('retire',equipment_id=0))),t,100,100)
        self.assertTrue(tr.accepted);self.assertEqual(s.initial_mass,13)
        self.assertEqual((s.refined,s.scrap,s.dispersed,s.inaccessible),(3,F(3,2),F(11,3),F(11,6)))
        self.assertEqual(sum(e.mass for e in s.equipment),3)
        self.assertEqual((tr.energy,tr.labor,tr.food),(9,9,9));check_ledgers(s)

    def test_no_phase_bootstrap_and_failed_atomicity(self):
        for stock,orders in [({'virgin':1},(O('mine'),O('refine'))),
                             ({'scrap':1},(O('recycle'),O('build'))),
                             ({'equipment':[Equipment(0,mass=1,built=-3,expires=1)]},(O('retire',equipment_id=0),O('recycle')))]:
            t=tech();s=ResourceState(**stock);begin_tick(s,t,1);before=deepcopy(vars(s))
            tr=commit_plan(s,P(orders),t,100,100)
            self.assertFalse(tr.accepted);self.assertEqual(vars(s),before)

    def test_permutation_invariant_atomic_batch(self):
        t=tech();initial=ResourceState(virgin=1,extracted=1,refined=1,scrap=1)
        expected=None
        for orders in permutations((O('mine'),O('refine'),O('build'),O('recycle'))):
            s=deepcopy(initial);begin_tick(s,t,1)
            before=deepcopy(vars(s));q=quote_plan(s,P(orders),t,100,100);self.assertEqual(vars(s),before)
            self.assertTrue(q.accepted);commit_plan(s,P(orders),t,100,100)
            if expected is None:expected=vars(s)
            self.assertEqual(vars(s),expected)

    def test_energy_labor_food_and_capacity_are_separate_constraints(self):
        for constraint in ('energy','labor','food','capacity:recycle'):
            t=tech()
            if constraint=='energy':t=replace(t,delivered_energy=0)
            if constraint.startswith('capacity'):
                r=dict(t.recipes);r['recycle']=replace(r['recycle'],capacity=0);t=replace(t,recipes=r)
            s=ResourceState(scrap=1);begin_tick(s,t,1);before=deepcopy(vars(s))
            tr=commit_plan(s,P((O('recycle'),)),t,0 if constraint=='labor' else 100,0 if constraint=='food' else 100)
            self.assertEqual(tr.reason,constraint);self.assertEqual(vars(s),before)

    def test_service_is_shared_finite_and_retirement_is_once(self):
        t=tech(service_per_equipment=2);s=ResourceState(equipment=[Equipment(0,built=0,expires=4)])
        begin_tick(s,t,1)
        for orders,reason in [((O('operate',2,0),O('operate',1,0)),'equipment_service_capacity'),
                              ((O('retire',1,0),O('retire',1,0)),'invalid_retirement')]:
            self.assertEqual(quote_plan(s,P(orders),t,100,100).reason,reason)
        self.assertTrue(commit_plan(s,P((O('operate',2,0),)),t,100,100).accepted)
        self.assertEqual(quote_plan(s,P((O('operate',1,0),)),t,100,100).reason,'phase_already_committed')

    def test_dead_owner_stock_not_deleted_and_expired_stock_no_service(self):
        t=tech(equipment_mass=3);s=ResourceState(equipment=[Equipment(0,owner=999,mass=3,built=-3,expires=0)])
        begin_tick(s,t,1)
        self.assertEqual(quote_plan(s,P((O('operate',1,0),)),t,100,100).reason,'equipment_unavailable')
        self.assertEqual(s.initial_mass,3);self.assertEqual(sum(e.mass for e in s.equipment),3)

    def test_storage_spill_and_heat_separate_from_material_loss(self):
        t=replace(tech(recycle_yield=0),delivered_energy=3,storage_capacity=1)
        s=ResourceState(scrap=2)
        for tick in (1,2):
            begin_tick(s,t,tick);self.assertTrue(commit_plan(s,P((O('recycle'),)),t,100,100).accepted);end_tick(s,t)
        self.assertEqual((s.inaccessible,s.heat_rejected,s.cumulative_delivered,s.storage,s.cumulative_spill),(2,2,6,1,3))
        self.assertEqual(s.initial_mass,2)

    def test_ideal_loop_no_virgin_extraction_and_positive_energy(self):
        t=replace(tech(),delivered_energy=3,lifetime=2)
        s=ResourceState(refined=1,scrap=1,equipment=[Equipment(0,built=-1,expires=1)])
        for tick in range(1,41):
            begin_tick(s,t,tick)
            tr=commit_plan(s,P((O('retire',equipment_id=s.equipment[0].id),O('recycle'),O('build'))),t,3,3)
            self.assertTrue(tr.accepted);end_tick(s,t)
            self.assertEqual((s.virgin,s.refined,s.scrap,s.inaccessible,s.initial_mass),(0,1,1,0,3))
        self.assertEqual(s.heat_rejected,120)

    def test_mismatched_machine_mass_is_rejected(self):
        s=ResourceState(equipment=[Equipment(0,mass=3)])
        with self.assertRaises(ValueError):begin_tick(s,tech(),1)

    def test_initial_storage_cannot_exceed_installed_capacity(self):
        s=ResourceState(storage=2);before=deepcopy(vars(s))
        with self.assertRaises(ValueError):begin_tick(s,tech(),1)
        self.assertEqual(vars(s),before)

    def test_tamper_detected_without_assertions(self):
        s=ResourceState(virgin=1);s.virgin+=1
        with self.assertRaises(RuntimeError):check_ledgers(s)

if __name__=='__main__':unittest.main()
