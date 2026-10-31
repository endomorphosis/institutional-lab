"""Synthetic exact controls; no calibrated material or energy coefficients."""
from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from institutional_lab.circular_resources import (
    Equipment, Recipe, ResourceTechnology, ResourceState, ResourceOrder,
    ResourcePlan, begin_tick, end_tick, quote_plan, commit_plan, check_ledgers,
)


def technology(**kwargs):
    recipes = {op: Recipe(energy=1, labor=1, food=0, capacity=10)
               for op in ('mine', 'refine', 'build', 'retire', 'recycle', 'operate')}
    return ResourceTechnology(recipes=recipes, **kwargs)


class CircularResourceTests(unittest.TestCase):
    def transact(self, state, tech, *orders, labor=100, food=100):
        begin_tick(state, tech, state.tick + 1)
        result = commit_plan(state, ResourcePlan(orders), tech, labor, food)
        end_tick(state, tech)
        return result

    def test_exact_fraction_stocks_and_json(self):
        state = ResourceState(extracted=1)
        tech = technology(refine_yield=F(2, 3), loss_to_inaccessible=F(1, 4))
        result = self.transact(state, tech, ResourceOrder('refine'))
        self.assertTrue(result.accepted)
        self.assertEqual(state.refined, F(2, 3))
        self.assertEqual(state.inaccessible, F(1, 12))
        self.assertEqual(state.dispersed, F(1, 4))
        self.assertEqual(json.loads(json.dumps(state.report()))['stocks']['refined'], '2/3')
        check_ledgers(state)

    def test_snapshot_blocks_same_phase_bootstrap(self):
        state = ResourceState(virgin=1)
        tech = technology()
        begin_tick(state, tech, 1)
        before = deepcopy(state)
        result = commit_plan(state, ResourcePlan((ResourceOrder('mine'), ResourceOrder('refine'))), tech, 100, 100)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, 'stock:extracted')
        self.assertEqual(before, state)

    def test_all_failures_are_atomic(self):
        for resource, tech, labor, food in (
            ('energy', technology(delivered_energy=0), 1, 1),
            ('labor', technology(), 0, 1),
            ('food', replace(technology(), recipes={**technology().recipes,
                 'mine': Recipe(food=2)}), 1, 0),
            ('capacity:mine', replace(technology(), recipes={**technology().recipes,
                 'mine': Recipe(capacity=0)}), 1, 1),
        ):
            with self.subTest(resource=resource):
                state = ResourceState(virgin=1)
                begin_tick(state, tech, 1)
                before = deepcopy(state)
                result = commit_plan(state, ResourcePlan((ResourceOrder('mine'),)), tech, labor, food)
                self.assertEqual(result.reason, resource)
                self.assertEqual(state, before)

    def test_quote_pure_and_detached(self):
        state = ResourceState(virgin=1)
        tech = technology()
        begin_tick(state, tech, 1)
        before = deepcopy(state)
        result = quote_plan(state, ResourcePlan((ResourceOrder('mine'),)), tech, 1, 0)
        self.assertTrue(result.accepted)
        result.resulting_state.virgin = F(99)
        self.assertEqual(state, before)

    def test_initial_storage_above_capacity_rejected(self):
        state=ResourceState(storage=2)
        before=deepcopy(state)
        with self.assertRaises(ValueError): begin_tick(state,technology(storage_capacity=1),1)
        self.assertEqual(state,before)

    def test_storage_spill_use_identity(self):
        state = ResourceState(virgin=4, storage=1)
        tech = technology(delivered_energy=3, storage_capacity=1)
        self.transact(state, tech, ResourceOrder('mine'))
        self.assertEqual((state.storage, state.cumulative_spill, state.cumulative_used), (1, 2, 1))
        self.transact(state, tech, ResourceOrder('mine'))
        self.assertEqual((state.storage, state.cumulative_spill, state.cumulative_used), (1, 4, 2))
        self.assertEqual(state.initial_energy + state.cumulative_delivered,
                         state.storage + state.heat_rejected + state.cumulative_spill)

    def test_no_second_accepted_plan_in_phase(self):
        state = ResourceState(virgin=2)
        tech = technology()
        begin_tick(state, tech, 1)
        plan = ResourcePlan((ResourceOrder('mine'),))
        self.assertTrue(commit_plan(state, plan, tech, 1, 0).accepted)
        before = deepcopy(state)
        self.assertEqual(commit_plan(state, plan, tech, 1, 0).reason, 'phase_already_committed')
        self.assertEqual(state, before)

    def test_expired_equipment_remains_embodied_without_collection(self):
        state = ResourceState(equipment=[Equipment(0, built=-4, expires=0)])
        tech = technology()
        result = self.transact(state, tech, ResourceOrder('operate', equipment_id=0))
        self.assertFalse(result.accepted)
        self.assertEqual(state.initial_mass, state.equipment[0].mass)
        self.assertEqual(state.scrap, 0)

    def test_paid_collection_loss(self):
        state = ResourceState(equipment=[Equipment(0, mass=3)])
        tech = technology(collection_yield=F(2, 3), equipment_mass=3)
        result = self.transact(state, tech, ResourceOrder('retire', equipment_id=0))
        self.assertTrue(result.accepted)
        self.assertEqual((state.scrap, state.inaccessible, state.equipment), (2, 1, []))
        self.assertEqual(result.energy, 1)
        self.assertEqual(result.labor, 1)

    def test_new_equipment_not_operable_until_next_tick(self):
        state = ResourceState(refined=1)
        tech = technology()
        begin_tick(state, tech, 1)
        bad = quote_plan(state, ResourcePlan((ResourceOrder('build'), ResourceOrder('operate', equipment_id=0))), tech, 100, 0)
        self.assertEqual(bad.reason, 'equipment_unavailable')
        result = commit_plan(state, ResourcePlan((ResourceOrder('build'),)), tech, 1, 0)
        self.assertTrue(result.accepted)
        end_tick(state, tech)
        result = self.transact(state, tech, ResourceOrder('operate', equipment_id=0))
        self.assertEqual(result.service, {0: 1})

    def test_full_lifetime_last_use_then_collection(self):
        state = ResourceState(equipment=[Equipment(0, built=0, expires=4)])
        tech = technology()
        for tick in range(1, 5):
            orders = [ResourceOrder('operate', equipment_id=0)]
            if tick == 4:
                orders.append(ResourceOrder('retire', equipment_id=0))
            result = self.transact(state, tech, *orders)
            self.assertTrue(result.accepted)
            self.assertEqual(result.service, {0: 1})
        self.assertEqual(state.equipment, [])
        self.assertEqual(state.scrap, 1)

    def test_aggregate_machine_capacity(self):
        state = ResourceState(equipment=[Equipment(0)])
        tech = technology()
        result = self.transact(state, tech, ResourceOrder('operate', equipment_id=0), ResourceOrder('operate', equipment_id=0))
        self.assertEqual(result.reason, 'equipment_service_capacity')

    def test_permuted_plans_identical(self):
        a = ResourceState(virgin=1, extracted=1, refined=1, scrap=1)
        b = deepcopy(a)
        tech = technology()
        orders = tuple(ResourceOrder(op) for op in ('mine', 'refine', 'build', 'recycle'))
        self.assertTrue(self.transact(a, tech, *orders).accepted)
        self.assertTrue(self.transact(b, tech, *reversed(orders)).accepted)
        self.assertEqual(a, b)

    def test_perfect_and_lossy_repeated_cycles(self):
        for yield_ in (F(1), F(1, 2)):
            state = ResourceState(refined=8)
            tech = technology(recycle_yield=yield_)
            for _ in range(3):
                self.assertTrue(self.transact(state, tech, ResourceOrder('build', state.refined)).accepted)
                retire = tuple(ResourceOrder('retire', equipment_id=e.id) for e in state.equipment)
                self.assertTrue(self.transact(state, tech, *retire).accepted)
                self.assertTrue(self.transact(state, tech, ResourceOrder('recycle', state.scrap)).accepted)
                check_ledgers(state)
            self.assertEqual(state.refined, 8 * yield_ ** 3)
            self.assertEqual(state.inaccessible, 8 * (1 - yield_ ** 3))

    def test_validation_and_no_free_repair(self):
        for value in (-1, 0.5, True):
            with self.assertRaises(ValueError):
                ResourceState(virgin=value)
        with self.assertRaises(ValueError):
            technology(recycle_yield=2)
        state = ResourceState(equipment=[Equipment(0)])
        result = self.transact(state, technology(), ResourceOrder('repair', equipment_id=0))
        self.assertEqual(result.reason, 'unsupported_operation:repair')

    def test_runtime_invariant_not_assert(self):
        state = ResourceState(virgin=1)
        state.virgin += 1
        with self.assertRaises(RuntimeError):
            check_ledgers(state)


if __name__ == '__main__':
    unittest.main()
