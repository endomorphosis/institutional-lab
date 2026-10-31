"""Exact runtime bridges to conditional Lean arithmetic, not program refinement.
No ordinary-world stepping or stochastic population/institutional experiment.
"""
from copy import deepcopy
from fractions import Fraction as F
from types import SimpleNamespace
import unittest

from institutional_lab.circular_resources import (
    Equipment, ResourceState, ResourceOrder, ResourcePlan,
    begin_tick, end_tick, commit_plan, check_ledgers,
)
from institutional_lab.reproductive_ecology import ReproductiveWorld
from validation.v16_headroom.common_fixture import technology


class GovernanceHeadroomArithmeticTests(unittest.TestCase):
    def test_worker_food_residual_budget(self):
        harvest = set(range(13))
        care = set(range(13, 17))
        industry = {17, 18}
        governance = {19}
        all_sets = [harvest, care, industry, governance]
        self.assertEqual(set.union(*all_sets), set(range(20)))
        self.assertEqual(sum(map(len, all_sets)), len(set.union(*all_sets)))
        baseline = 2 * 24 + 4 + 2
        self.assertEqual(baseline, 54)
        for service, expected in ((12, -3), (20, 5)):
            gross = 4 * len(harvest) + service
            net = gross - len(harvest)
            self.assertEqual(net - baseline, expected)
        residual = 59 - baseline - 2
        self.assertEqual(residual, 3)
        self.assertLess(residual, 2 + 2)  # cannot pay2 dividend AND retain2
        bank, personal, dividend = F(3), F(7), F(2)
        self.assertEqual((bank-dividend)+(personal+dividend), bank+personal)
        self.assertEqual(bank-dividend, 1)  # transfer does not create reserve

    def test_useful_token_allocation_and_exact_energy(self):
        tokens = [2] * 7 + [1] * 6
        self.assertEqual(len(tokens), 13)
        self.assertEqual(sum(tokens), 20)
        self.assertTrue(all(t <= 2 for t in tokens))
        self.assertEqual(sum(4+t for t in tokens), 72)
        tech = technology()
        self.assertEqual(tech.service_per_equipment, 5)
        self.assertEqual(tech.recipes['operate'].capacity, 20)
        energy = (tech.recipes['recycle'].energy + tech.recipes['build'].energy
                  + 20 * tech.recipes['operate'].energy)
        self.assertEqual(energy, F(4))
        self.assertEqual(energy, tech.delivered_energy)
        self.assertEqual(10 * energy, 40)  # Lean's denominator-cleared units

    def test_actual_growth_function_preserves_conditional_band(self):
        # Call actual production formula, no initialized population or stepping.
        probe = SimpleNamespace(config=SimpleNamespace(renewable_regrowth_fraction=.2),
                                groups=[dict(growth=120, capacity=500, biomass=400)])
        for biomass in range(400, 429):
            probe.groups[0]['biomass'] = biomass
            actual = ReproductiveWorld.renewable_growth(probe, 0)
            expected = min(120, 500-biomass, biomass//5)
            self.assertEqual(actual, expected)
            self.assertGreaterEqual(biomass+actual, 400+72)
            next_biomass = biomass+actual-72
            self.assertGreaterEqual(next_biomass, 408)
            self.assertLessEqual(next_biomass, 428)
        self.assertEqual(428+min(120, 500-428, 428//5)-72, 428)

    @staticmethod
    def initial_state():
        return ResourceState(refined=1, scrap=1, equipment=[
            Equipment(id=i, built=i-3, expires=i+1) for i in range(4)])

    @staticmethod
    def orders(state, service=5):
        return ResourcePlan(tuple(
            [ResourceOrder('operate', quantity=service, equipment_id=e.id)
             for e in state.equipment] +
            [ResourceOrder('retire', equipment_id=min(state.equipment,
                                                     key=lambda e: e.expires).id),
             ResourceOrder('recycle'), ResourceOrder('build')]))

    def test_funded_finite_replacement_kernel_cycle(self):
        tech, state = technology(), self.initial_state()
        for tick in range(1, 5):
            begin_tick(state, tech, tick)
            tr = commit_plan(state, self.orders(state), tech,
                             available_labor=2, funded_food=2)
            self.assertTrue(tr.accepted, tr.reason)
            self.assertEqual((tr.energy, tr.labor, tr.food), (F(4), F(2), F(2)))
            self.assertEqual(sum(tr.service.values()), 20)
            self.assertEqual((state.refined, state.scrap), (F(1), F(1)))
            self.assertEqual(sum(e.mass for e in state.equipment), 4)
            self.assertEqual(sorted(e.expires-tick for e in state.equipment), [1,2,3,4])
            end_tick(state, tech)
            self.assertTrue(check_ledgers(state))
            self.assertEqual(state.initial_mass, F(6))
            self.assertEqual(state.cumulative_used, 4*tick)
            self.assertEqual(state.heat_rejected, 4*tick)

    def test_energy_shortfall_cannot_buy_same_service(self):
        tech, state = technology(energy=3), self.initial_state()
        begin_tick(state, tech, 1)
        before = deepcopy(state)
        tr = commit_plan(state, self.orders(state), tech,
                         available_labor=2, funded_food=2)
        self.assertFalse(tr.accepted)
        self.assertEqual(tr.reason, 'energy')
        self.assertEqual(state, before)


if __name__ == '__main__':
    unittest.main()
