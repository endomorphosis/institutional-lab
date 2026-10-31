"""Mechanism regressions, not empirical support for regime/genetic claims."""
from dataclasses import fields, replace
import unittest

from institutional_lab.coevolution import CoevolutionConfig, CoevolutionWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.resistance import ResistanceConfig, ResistanceWorld, run


class ResistanceTests(unittest.TestCase):
    def world(self, seed=2, **kwargs):
        return ResistanceWorld(seed, ResistanceConfig(**kwargs))

    @staticmethod
    def ready_victory(world):
        world.resistance_metrics['coalition_attempts'] += 1
        world.resistance_metrics['coalition_wins'] += 1

    def test_validation(self):
        for kwargs in ({'resistance_enabled': 1}, {'extraction_cap': True},
                {'resistance_cost': -1}, {'resistance_network_degree': .5},
                {'resistance_cross_group': 2}, {'resistance_benefit': float('nan')},
                {'capture_strength': -1}, {'grievance_learning': True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                ResistanceConfig(**kwargs)
        for args in ((-1,), (float('inf'),), (True,), (1, -1), (1, True), (1, 0, -.5)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                ResistanceWorld.contest_probability(*args)

    def test_disabled_exact_v07_parity_and_all_rng_streams(self):
        c = ResistanceConfig(resistance_enabled=False, horizon=18, trace=True)
        old = CoevolutionWorld(9, CoevolutionConfig(**{f.name: getattr(c, f.name) for f in fields(CoevolutionConfig)}))
        new = ResistanceWorld(9, c)
        for _ in range(c.horizon):
            old.step(); new.step()
            for name in ('rng', 'conflict_rng', 'strategic_rng', 'trait_rng', 'attitude_rng'):
                self.assertEqual(getattr(old, name).getstate(), getattr(new, name).getstate(), name)
        a, b = old.report(), new.report()
        for key in a:
            if key not in ('config', 'model', 'limits'):
                self.assertEqual(a[key], b[key], key)
        self.assertFalse(any(b['resistance_metrics'].values()))
        self.assertEqual(b['resistance_events'], [])

    def test_founder_norms_independent_of_social_labels_and_regimes(self):
        c = ResistanceConfig()
        a = ResistanceWorld(3, c)
        b = ResistanceWorld(3, replace(c, identity_alignment='aligned'), REGIMES[1:] + REGIMES[:1])
        self.assertEqual(a.initial_political_hash, b.initial_political_hash)
        self.assertEqual(a.initial_political_states, b.initial_political_states)
        self.assertNotEqual(a.initial_identity_hash, b.initial_identity_hash)
        self.assertTrue(all(state['grievance'] == 0 for state in a.political_states.values()))

    def test_extraction_is_transfer_and_protects_meal_floor(self):
        w = self.world(initial_food=20, extraction_favoritism=.75,
                       ideology_preferences_enabled=False)
        si = 2
        before = w.inventory()
        w._extract(si)
        self.assertEqual(w.inventory(), before)
        event = w.resistance_events[-1]
        plan = event['plan']
        self.assertGreater(plan['total'], 0)
        self.assertEqual(sum(plan['payments'].values()), sum(plan['receipts'].values()))
        self.assertEqual(w.resistance_metrics['extraction_food'], plan['total'])
        for pid in plan['payments']:
            self.assertGreaterEqual(w.people[pid].food, 2)
        # Every social label has the same feasible floor and base schedule.
        for person in w.living(society=si):
            shift = max(0, person.food - 2)
            person.food -= shift
            w.societies[si]['bank'] += shift
        self.assertEqual(w._extraction_plan(si, 5, True)['total'], 0)
        w.check()

    def test_actual_burden_and_horizontal_culture_are_separate(self):
        w = self.world(grievance_learning=1, grievance_decay=0, resistance_social_learning=0)
        genomes = {pid: dict(g) for pid, g in w.genomes.items()}
        a, b = w.people[0], w.people[1]
        w.political_states[a.pid]['last_burden'] = 2
        w._learn_grievance(a.society)
        self.assertEqual(w.political_states[a.pid]['grievance'], 1)
        self.assertEqual(w.political_states[b.pid]['grievance'], 0)
        w.config = replace(w.config, resistance_social_learning=1)
        w.political_contacts[b.pid] = [a.pid]
        w._learn_grievance(a.society)
        self.assertEqual(w.political_states[b.pid]['grievance'], 1)
        self.assertEqual(w.political_states[b.pid]['resistance_norm'], w.political_states[a.pid]['resistance_norm'])
        self.assertEqual(w.genomes, genomes)

    def test_marginal_pivotality_not_whole_success_reward(self):
        w = self.world(resistance_norm_weight=0, resistance_benefit=8)
        si = 0
        candidate = next(p for p in w.living(society=si) if p.pid != w.societies[si]['controller'])
        for p in w.living(society=si):
            w.political_states[p.pid]['grievance'] = 1
            w.political_states[p.pid]['last_join'] = True
        peers = [p.pid for p in w.living(society=si) if p.pid != candidate.pid]
        x = w.participation_incentive(candidate.pid, si, peers)
        n = len(w.living(society=si, adult=True)) - 2
        elite_count = len(w._elites(si))
        self.assertAlmostEqual(x['p_abstain'], w.contest_probability(n, 0, elite_count))
        self.assertAlmostEqual(x['p_join'], w.contest_probability(n + 1, 0, elite_count))
        self.assertAlmostEqual(x['net'], (x['p_join'] - x['p_abstain']) * x['benefit'] - x['cost'])
        self.assertLess(x['net'], 0)
        self.assertGreater(x['p_join'] * x['benefit'] - x['cost'], 0)

    def test_fine_forecast_is_capped_by_real_surplus(self):
        w = self.world(initial_food=3, repression_fine=100)
        p = next(p for p in w.living(society=0) if p.pid != w.societies[0]['controller'])
        x = w.participation_incentive(p.pid, 0, loyal_security=1)
        self.assertEqual(x['sanction_cap'], 0)
        self.assertEqual(x['expected_sanction'], 0)
        with self.assertRaises(ValueError):
            w.participation_incentive(p.pid, 0, loyal_security=-1)

    def test_zero_capacity_emits_no_security_offer(self):
        w = self.world(security_capacity=0)
        w._respond(0)
        self.assertFalse(any(e['event'] == 'security_offer' for e in w.resistance_events))

    def test_security_purchase_is_funded_and_no_food_is_minted(self):
        w = self.world(initial_food=30, security_wage=1, repression_cost=1,
            concession_budget=0, resistance_benefit=0, resistance_norm_weight=0)
        si = 2
        for p in w.living(society=si):
            w.political_states[p.pid]['grievance'] = .7
        for pid in w._elites(si):
            w._political_rents[pid] = 20
        before = w.inventory()
        guards = w._respond(si)
        self.assertTrue(guards)
        self.assertEqual(w.outflows['political_repression'], len(guards))
        self.assertEqual(before - w.inventory(), len(guards))
        self.assertEqual(w.resistance_metrics['security_wages'], len(guards))
        w.check()

    def test_concession_reduces_grievance_only_after_actual_transfer(self):
        w = self.world(initial_food=30, security_capacity=0, concession_budget=3)
        si = 2
        for p in w.living(society=si):
            w.political_states[p.pid]['grievance'] = .7
        for pid in w._elites(si):
            w._political_rents[pid] = 20
        before = w.inventory()
        w._respond(si)
        choice = w.resistance_events[-1]['selected']
        self.assertEqual(choice['kind'], 'concession')
        self.assertEqual(w.inventory(), before)
        self.assertEqual(sum(choice['funding'].values()), sum(choice['transfers'].values()))
        self.assertEqual(w.resistance_metrics['concession_food'], choice['amount'])
        for pid, amount in choice['transfers'].items():
            self.assertAlmostEqual(w.political_states[pid]['grievance'], max(0., .7 - .25 * amount))
        w.check()

    def test_direct_inherited_death_synchronizes_political_record(self):
        w = self.world()
        w._kill(w.people[0], 'audit')
        self.assertEqual(w.resistance_metrics['political_deaths'], 1)
        w.check()

    def test_transition_is_paid_and_leader_does_not_revert(self):
        w = self.world(initial_food=30, transition_cost=3, capture_strength=0)
        si = 2
        coalition = [p.pid for p in w.living(society=si) if p.pid != w.societies[si]['controller']][:5]
        for pid in coalition:
            w.political_states[pid]['resistance_norm'] = 1
        before = w.inventory()
        self.ready_victory(w)
        self.assertTrue(w._replacement(si, coalition))
        controller = w.societies[si]['controller']
        self.assertIn(controller, coalition)
        self.assertEqual(w.societies[si]['regime'], 'resident_vote')
        w._choose_controller(si)
        self.assertEqual(w.societies[si]['controller'], controller)
        self.assertEqual(before - w.inventory(), 3)
        self.assertEqual(w.resistance_metrics['elite_captures'], 0)
        w.check()

    def test_new_capture_is_wealth_override_not_regime_label(self):
        w = self.world(initial_food=8, transition_cost=0, capture_strength=1)
        si = 1
        coalition = [p.pid for p in w.living(society=si) if p.pid != w.societies[si]['controller']][:3]
        winner = coalition[0]
        # Conserved redistribution sets a concentrated revolutionary resource base.
        for p in w.living(society=si):
            if p.pid != winner:
                shift = max(0, p.food - 2)
                p.food -= shift
                w.people[winner].food += shift
        for pid in coalition:
            w.political_states[pid]['resistance_norm'] = .5
        self.ready_victory(w)
        w._replacement(si, coalition)
        event = w.resistance_events[-1]
        self.assertEqual(event['equal_ballot_regime'], 'resident_vote')
        self.assertEqual(event['regime'], 'hereditary')
        self.assertTrue(event['elite_capture'])
        w.check()
        # A unanimous one-person constitutional choice is not a wealth override.
        self.ready_victory(w)
        w._replacement(si, [coalition[1]])
        self.assertFalse(w.resistance_events[-1]['elite_capture'])
        w.check()

    def test_insufficient_transition_blocks_replacement(self):
        w = self.world(initial_food=2, transition_cost=2)
        si = 2
        old = w.societies[si]['controller']
        coalition = [p.pid for p in w.living(society=si) if p.pid != old][:2]
        self.ready_victory(w)
        self.assertFalse(w._replacement(si, coalition))
        self.assertEqual(w.societies[si]['controller'], old)
        self.assertEqual(w.resistance_metrics['transition_blocked'], 1)
        self.assertEqual(w.outflows['political_transition'], 0)
        w.check()

    def test_birth_death_cultural_ledger_and_trace_accounting(self):
        r = run(2, ResistanceConfig(environment='abundant', initial_food=18,
            horizon=20, trace=True, resistance_benefit=30, resistance_norm_weight=3))
        m = r['resistance_metrics']
        self.assertGreater(m['participations'], 0)
        self.assertGreater(m['political_births'], 0)
        self.assertGreater(m['political_deaths'], 0)
        self.assertEqual(m['political_births'], sum(s['births'] for s in r['societies']))
        self.assertEqual(m['political_deaths'], sum(s['deaths'] for s in r['societies']))
        self.assertEqual(r['ledger']['balance'], 0)
        self.assertEqual(r['trace'][-1]['inventory'], r['ledger']['remaining'])
        self.assertEqual(r['trace'][-1]['outflows'], r['ledger']['outflows'])
        self.assertEqual(len(r['resistance_trajectories']), 60)
        for row in r['selection_decomposition']:
            if row['residual'] is not None:
                self.assertAlmostEqual(row['residual'], 0)
        for e in r['resistance_events']:
            if e['event'] == 'political_birth':
                self.assertEqual(e['grievance'], 0)
            elif e['event'] == 'participation':
                self.assertGreaterEqual(e['marginal_pivotality'], 0)
                self.assertLessEqual(e['marginal_pivotality'], 1)
                if e['joined']:
                    self.assertTrue(e['affordable'])
                    self.assertGreater(e['net'], 0)

    def test_public_forecast_rejects_ineligible_callers_and_invalid_peers(self):
        w = self.world()
        ruler = w.societies[0]['controller']
        actor = next(p.pid for p in w.living(society=0) if p.pid != ruler)
        for pid, si, peers, guards in ((ruler, 0, None, 0), (999, 0, None, 0),
                (actor, 99, None, 0), (actor, 0, [actor], 0), (actor, 0, [999], 0),
                (actor, 0, [ruler, ruler], 0), (actor, 0, None, 100),
                (actor, 0, [w.living(society=1)[0].pid], 0)):
            with self.subTest(pid=pid, si=si, peers=peers, guards=guards), self.assertRaises(ValueError):
                w.participation_incentive(pid, si, peers, guards)
        w.people[actor].age = 0
        with self.assertRaises(ValueError):
            w.participation_incentive(actor, 0)

    def test_broad_voice_preference_has_independent_zero_control(self):
        a = self.world(initial_food=18, transition_cost=0)
        b = self.world(initial_food=18, transition_cost=0, constitutional_voice_weight=0)
        coalition = [p.pid for p in a.living(society=2) if p.pid != a.societies[2]['controller']][:4]
        for w in (a, b):
            self.ready_victory(w)
            w._replacement(2, coalition)
        e, f = a.resistance_events[-1], b.resistance_events[-1]
        for first, second in zip(e['ballots'], f['ballots']):
            for regime in REGIMES:
                expected = a.political_states[first['pid']]['resistance_norm'] * e['franchise_coverage'][regime]
                self.assertAlmostEqual(first['utilities'][regime] - second['utilities'][regime], expected)
        self.assertEqual(a.config.resistance_norm_weight, b.config.resistance_norm_weight)

    def test_extinction_records_null_not_zero_grievance(self):
        r = run(3, ResistanceConfig(environment='scarce', horizon=35, initial_food=0,
            institutional_learning=0, exit_probability=0))
        extinct = [row for row in r['resistance_trajectories'] if not row['population']]
        self.assertTrue(extinct)
        self.assertTrue(all(row['grievance_mean'] is None and row['resistance_norm_mean'] is None for row in extinct))


if __name__ == '__main__':
    unittest.main()
