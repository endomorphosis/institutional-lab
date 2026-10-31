"""Executable bridge to CircularResources.lean, not a Python refinement proof."""
from fractions import Fraction as F
import unittest
from institutional_lab.circular_resources import (
    ResourceState, ResourceTechnology, ResourceOrder, ResourcePlan, Equipment,
    begin_tick, end_tick, commit_plan, check_ledgers,
)


class FormalBridgeTests(unittest.TestCase):
    def test_fractional_yield_routes_all_residues(self):
        tech = ResourceTechnology(refine_yield=F(2, 3), loss_to_inaccessible=F(3, 5))
        state = ResourceState(extracted=F(7, 9))
        begin_tick(state, tech, 1)
        transition = commit_plan(state, ResourcePlan((ResourceOrder('refine', F(7, 9)),)), tech, 1, 0)
        self.assertTrue(transition.accepted)
        self.assertEqual((state.refined, state.dispersed, state.inaccessible),
                         (F(14, 27), F(14, 135), F(7, 45)))
        # Common denominator 135 turns runtime routing into the Int theorem:
        self.assertEqual(70 + 14 + 21, 105)
        self.assertEqual(state.refined + state.dispersed + state.inaccessible, state.initial_mass)
        end_tick(state, tech)
        self.assertTrue(check_ledgers(state))

    def test_lossless_material_fixed_point_has_positive_heat(self):
        tech = ResourceTechnology(delivered_energy=4, lifetime=1)
        state = ResourceState(refined=1, scrap=1, equipment=[Equipment(0, mass=1, built=0, expires=1)])
        # Normalized state omits cumulative energy, identifiers and calendar origin,
        # but retains all stocks, relative equipment dates and storage.
        def signature(s):
            return (s.virgin, s.extracted, s.refined, s.scrap, s.dispersed,
                    s.inaccessible, s.storage,
                    tuple((e.mass, e.owner, e.built-s.tick, e.expires-s.tick) for e in s.equipment))
        initial = signature(state)
        for tick in range(1, 9):
            begin_tick(state, tech, tick)
            eid = state.equipment[0].id
            transition = commit_plan(state, ResourcePlan((
                ResourceOrder('operate', equipment_id=eid),
                ResourceOrder('retire', equipment_id=eid),
                ResourceOrder('recycle'), ResourceOrder('build'))), tech, 3, 0)
            self.assertTrue(transition.accepted, transition.reason)
            self.assertEqual(transition.service, {eid: 1})
            self.assertEqual((transition.energy, transition.labor), (4, 3))
            end_tick(state, tech)
            self.assertEqual(signature(state), initial)
            self.assertEqual(state.heat_rejected, 4*tick)
            self.assertEqual(state.initial_mass, 3)
            self.assertTrue(check_ledgers(state))
        # This exact runtime orbit is an arithmetic witness; it does not prove
        # arbitrary Python runs, human feasibility, or stochastic population ESS.

    def test_storage_dispatch_identity(self):
        tech = ResourceTechnology(delivered_energy=8, storage_capacity=3)
        state = ResourceState(extracted=1, storage=2)
        begin_tick(state, tech, 1)
        tr = commit_plan(state, ResourcePlan((ResourceOrder('refine'),)), tech, 1, 0)
        self.assertTrue(tr.accepted)
        end_tick(state, tech)
        self.assertEqual((state.storage, state.cumulative_used, state.cumulative_spill), (3, 1, 6))
        self.assertEqual(2 + 8, 1 + 6 + 3)
        self.assertEqual(state.heat_rejected, state.cumulative_used)

    def test_whole_worker_reference_matches_formal_budget(self):
        # This reference uses the production material kernel, but separate
        # deterministic demographic events, NOT normal RecruitmentWorld births.
        from validation.v14_controls.whole_worker_reference import run_whole_worker_reference
        result = run_whole_worker_reference(ticks=2)
        self.assertIsNone(result['failure'])
        self.assertEqual((result['births'], result['deaths']), (2, 2))
        for row in result['rows']:
            self.assertEqual((row['population'], row['adults'], row['children']), (24, 20, 4))
            self.assertEqual((row['food'], row['biomass'], row['capital']), (24, 144, 4))
            self.assertEqual(row['equipment_expiry_offsets'], [1, 2, 3, 4])
            shifts = {key: sum(F(a[key]) for a in row['assignments'].values())
                      for key in ('harvest', 'care', 'industry', 'reproduction')}
            self.assertEqual(shifts, dict(harvest=14, care=4, industry=2, reproduction=0))
            self.assertEqual(F(row['industrial_energy']), 2)
        # wholeWorkerReferenceBudget, in the same explicit synthetic units.
        self.assertEqual(14*4 + 12, 14 + 24*2 + 4 + 2)
        self.assertEqual(F(result['state']['energy']['cumulative_used']), 4)

    def test_constant_service_leak_bound(self):
        # At fixed service throughput q and fixed irreversible fraction ell>0,
        # leak=ell*q is fixed. This differs from an unsupported assumption that
        # *any* time-varying positive leak forces extinction.
        initial, service, leak = F(10), F(4), F(1, 3)
        for periods in range(31):
            lost = periods * leak
            remaining = initial - lost
            self.assertEqual(remaining + lost, initial)
            self.assertEqual(service <= remaining, service + periods*leak <= initial)
        self.assertLess(initial, service + 19*leak)


if __name__ == '__main__':
    unittest.main()
