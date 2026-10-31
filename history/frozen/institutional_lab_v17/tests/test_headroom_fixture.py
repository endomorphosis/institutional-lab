"""Prospective unit/exact and seed-0 development controls, never a holdout."""
from fractions import Fraction as F
import unittest
from institutional_lab.circular_resources import (Equipment, ResourceOrder, ResourcePlan,
    ResourceState, begin_tick, commit_plan, end_tick, check_ledgers)
from validation.v16_headroom.common_fixture import (_fund_food, _reserve_food, make_world, technology)


class HeadroomFixtureTests(unittest.TestCase):
    def test_common_recipe_exact_machine_recurrence(self):
        tech = technology()
        state = ResourceState(refined=1, scrap=1, equipment=[
            Equipment(id=i, built=i-3, expires=i+1) for i in range(4)])
        for tick in range(1, 9):
            begin_tick(state, tech, tick)
            due = min(state.equipment, key=lambda e: (e.expires, e.id))
            orders = [ResourceOrder('operate', 5, equipment_id=e.id) for e in state.equipment]
            orders += [ResourceOrder('retire', equipment_id=due.id),
                       ResourceOrder('recycle'), ResourceOrder('build')]
            paid = commit_plan(state, ResourcePlan(tuple(orders)), tech,
                               available_labor=2, funded_food=2)
            self.assertTrue(paid.accepted)
            self.assertEqual((paid.energy, paid.labor, paid.food), (F(4), F(2), F(2)))
            self.assertEqual(sum(paid.service.values()), 20)
            end_tick(state, tech)
            self.assertTrue(check_ledgers(state))
            self.assertEqual((state.refined, state.scrap, state.initial_mass), (1, 1, 6))
            self.assertEqual(sorted(e.expires-tick for e in state.equipment), [1, 2, 3, 4])
            self.assertEqual(state.cumulative_used, 4*tick)
            self.assertEqual(state.heat_rejected, 4*tick)
            self.assertEqual(state.cumulative_spill, 0)

    def test_actual_integrated_reference_tick_and_disjoint_workers(self):
        w, initial = make_world(seed=0)
        self.assertEqual([g['biomass'] for g in w.groups], [400]*3)
        self.assertEqual(sum(p.food for p in w.living())+sum(s['bank'] for s in w.societies), 564)
        self.assertEqual([r['material']['initial'] for r in initial['resources']], ['6']*3)
        w.step()
        self.assertFalse(any(e['event']=='plan_rejected' for e in w.circular_events))
        for site in w.control_plans[-1]['sites']:
            gi = site['group']
            care = {int(pid) for pid in site['care']}
            governance = set(site['governance'])
            industry = set(site['selected']['workers'])
            harvest = [e for e in w.reproductive_events if e['event']=='harvest' and e['group']==gi]
            workers = {e['pid'] for e in harvest}
            self.assertEqual([len(x) for x in (care, governance, industry, workers)], [4, 1, 2, 13])
            self.assertEqual(len(care | governance | industry | workers), 20)
            self.assertEqual(sum(e['amount'] for e in harvest), 72)
            self.assertEqual(sum(e['amount']-min(1, e['amount']) for e in harvest), 59)
            self.assertEqual(site['selected']['paid_service'], 20)
            self.assertEqual(site['selected']['costs'], dict(energy=4, labor=2, food=2))
            self.assertEqual(59-48-4-2, 5)  # Before extra F2, no dividend.
        self.assertEqual(w.outflows['governance_activity'], 6)
        self.assertEqual(w.outflows['maintenance'], 144)
        self.assertEqual(w.outflows['reproduction'], 12)  # Ordinary births, not forced.
        self.assertEqual(w.outflows['circular_process'], 6)
        w.check()

    def test_lower_service_reference_has_negative_three_margin(self):
        w, _ = make_world(seed=0, service=3)
        w.step()
        for gi in range(3):
            events = [e for e in w.reproductive_events if e['event']=='harvest' and e['group']==gi]
            self.assertEqual(len(events), 13)
            self.assertEqual(sum(e['amount'] for e in events), 64)
            net = sum(e['amount']-min(1, e['amount']) for e in events)
            self.assertEqual(net, 51)
            self.assertEqual(net-48-4-2, -3)
        w.check()

    def test_energy_three_throttles_service_not_unfunded_operation(self):
        w, _ = make_world(seed=0, energy=3)
        w.step()
        self.assertFalse(any(e['event']=='plan_rejected' for e in w.circular_events))
        for d in w.control_plans[-1]['sites']:
            self.assertEqual(d['selected']['candidate'], 'full_replacement')
            self.assertEqual(d['selected']['paid_service'], 10)
            self.assertEqual(d['selected']['costs']['energy'], 3)
            self.assertEqual(len(d['governance']), 1)
            self.assertEqual(len(d['care']), 4)
        w.check()

    def test_energy_one_chooses_subset_and_keeps_care_governance(self):
        w, _ = make_world(seed=0, energy=1)
        w.step()
        self.assertFalse(any(e['event']=='plan_rejected' for e in w.circular_events))
        for d in w.control_plans[-1]['sites']:
            self.assertEqual(d['selected']['candidate'], 'build')
            self.assertEqual(d['selected']['paid_service'], 0)
            self.assertEqual(d['selected']['costs']['energy'], 1)
            self.assertEqual(len(d['selected']['workers']), 1)
            self.assertEqual(len(d['governance']), 1)
            self.assertEqual(len(d['care']), 4)
            self.assertIn(dict(candidate='full_replacement', reason='energy'), d['rejected_candidates'])
        w.check()

    def test_unfunded_overhead_is_omitted_and_reported_not_counted(self):
        w, _ = make_world(seed=0, governance_food=10000)
        w.step()
        self.assertEqual(w.outflows['governance_activity'], 0)
        self.assertFalse(any(e['event']=='governance_committed' for e in w.circular_events))
        for d in w.control_plans[-1]['sites']:
            self.assertEqual(d['governance_requested_workers'], 1)
            self.assertEqual(d['governance_requested_food'], 10000)
            self.assertEqual(d['governance'], [])
            self.assertEqual(d['governance_omission'], 'governance_food_shortfall')
            self.assertEqual(len(d['care']), 4)
            self.assertIsNotNone(d['selected'])
        w.check()

    def test_unavailable_governance_workers_reported_without_free_shifts(self):
        w, _ = make_world(seed=0, governance_workers=100)
        w.step()
        self.assertEqual(w.outflows['governance_activity'], 0)
        for d in w.control_plans[-1]['sites']:
            self.assertEqual(d['governance_omission'], 'governance_labor_shortfall')
            self.assertEqual(d['governance'], [])
            self.assertEqual(len(d['care']), 4)
        w.check()

    def test_lossy_old_snapshot_chooses_recycle_instead_of_deadlocking(self):
        w, _ = make_world(seed=0, recovery=F(19, 20))
        w.step()
        self.assertTrue(all(s.refined == F(19, 20) for s in w.resource_states))
        w.step()
        self.assertFalse(any(e['event']=='plan_rejected' for e in w.circular_events))
        for d, state in zip(w.control_plans[-1]['sites'], w.resource_states):
            self.assertEqual(d['selected']['candidate'], 'recycle')
            self.assertTrue(d['unmet_replacement'])
            self.assertEqual(len(d['governance']), 1)
            self.assertEqual(state.refined, F(19, 10))
            self.assertEqual(state.inaccessible, F(1, 10))
            self.assertEqual(len(state.equipment), 3)
        w.check()

    def test_split_food_quote_and_reservation_prevent_duplicate_funds(self):
        w, _ = make_world(seed=0)
        people = w.living(group=0)
        private = {p.pid: 0 for p in w.living()}
        private[people[0].pid] = private[people[1].pid] = 1
        banks = {i: 0 for i in range(3)}
        before = dict(private)
        sources = _fund_food(w, 0, 2, private, banks)
        self.assertEqual(sources, ((people[0].pid, 1), (people[1].pid, 1)))
        self.assertEqual(private, before)
        _reserve_food(w, 0, sources, private, banks)
        self.assertIsNone(_fund_food(w, 0, 1, private, banks))
        self.assertTrue(all(v >= 0 for v in private.values()))

    def test_zero_overhead_benchmark_is_explicit(self):
        w, _ = make_world(seed=0, governance_workers=0, governance_food=0)
        w.step()
        self.assertEqual(w.outflows['governance_activity'], 0)
        for d in w.control_plans[-1]['sites']:
            self.assertEqual(d['governance_requested_workers'], 0)
            self.assertEqual(d['governance_requested_food'], 0)
            self.assertEqual(d['governance'], [])
            self.assertEqual(d['selected']['harvesters_available'], 14)
        w.check()


if __name__ == '__main__': unittest.main()
