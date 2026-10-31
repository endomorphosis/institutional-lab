"""Independent v0.8 audit: synthetic implementation checks, not political evidence."""
from copy import deepcopy
from dataclasses import fields, replace
import math
from random import Random
import unittest

from institutional_lab.coevolution import CoevolutionConfig, CoevolutionWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.resistance import ResistanceConfig, ResistanceWorld


class ResistanceAuditTests(unittest.TestCase):
    def test_disabled_parity_includes_every_inherited_report_and_random_stream(self):
        for seed in (17, 97):
            config = ResistanceConfig(resistance_enabled=False, horizon=17, trace=True)
            inherited = CoevolutionConfig(**{
                field.name: getattr(config, field.name) for field in fields(CoevolutionConfig)
            })
            old, new = CoevolutionWorld(seed, inherited), ResistanceWorld(seed, config)
            for _ in range(config.horizon):
                old.step()
                new.step()
                for name, rng in vars(old).items():
                    if isinstance(rng, Random):
                        self.assertEqual(rng.getstate(), getattr(new, name).getstate(), name)
                before, after = old.report(), new.report()
                for name, value in before.items():
                    if name not in ('model', 'config', 'limits'):
                        self.assertEqual(value, after[name], name)
            self.assertFalse(any(new.report()['resistance_metrics'].values()))

    def test_replay_includes_full_political_history(self):
        config = ResistanceConfig(horizon=19, trace=True)
        worlds = [ResistanceWorld(97, config) for _ in range(2)]
        for world in worlds:
            for _ in range(config.horizon):
                world.step()
        self.assertEqual(worlds[0].report(), worlds[1].report())

    def test_founder_politics_not_generated_from_regime_identity_or_genotype(self):
        config = ResistanceConfig()
        a = ResistanceWorld(97, config)
        b = ResistanceWorld(97, replace(config, identity_alignment='aligned'),
                            regimes=REGIMES[1:] + REGIMES[:1],
                            trait_override={'ingroup_help': 1, 'outgroup_hostility': 1})
        self.assertEqual(a.initial_political_hash, b.initial_political_hash)
        self.assertEqual(a.initial_political_states, b.initial_political_states)

    def test_participation_forecast_is_pure_and_target_genotypes_are_unobserved(self):
        world = ResistanceWorld(97)
        actor = next(p for p in world.living(society=0, adult=True)
                     if p.pid != world.societies[0]['controller'])
        peers = [p.pid for p in world.living(society=0, adult=True) if p.pid != actor.pid]
        world.political_states[actor.pid]['grievance'] = .8
        before = deepcopy(world.report())
        streams = {name: rng.getstate() for name, rng in vars(world).items()
                   if isinstance(rng, Random)}
        first = world.participation_incentive(actor.pid, 0, peers=peers)
        self.assertEqual(first, world.participation_incentive(actor.pid, 0, peers=peers))
        self.assertEqual(before, world.report())
        self.assertEqual(streams, {name: rng.getstate() for name, rng in vars(world).items()
                                   if isinstance(rng, Random)})
        for pid in peers:
            for locus in world.genomes[pid]:
                world.genomes[pid][locus] = 1 - world.genomes[pid][locus]
            world.people[pid].gene = 1 - world.people[pid].gene
        self.assertEqual(first, world.participation_incentive(actor.pid, 0, peers=peers))

    def test_marginal_support_removes_focal_actor_and_nonparticipating_incumbent(self):
        world = ResistanceWorld(97, ResistanceConfig(resistance_norm_weight=0.))
        ruler = world.societies[0]['controller']
        actor = next(p for p in world.living(society=0, adult=True) if p.pid != ruler)
        peers = [p.pid for p in world.living(society=0, adult=True)
                 if p.pid not in (actor.pid, ruler)]
        for pid in peers + [actor.pid]:
            world.political_states[pid]['last_join'] = True
            world.political_states[pid]['grievance'] = 1.
        forecast = world.participation_incentive(actor.pid, 0, peers=peers)
        elite_count = len(world._elites(0))
        self.assertEqual(forecast['belief'], 1.)
        self.assertEqual(forecast['p_join'], world.contest_probability(len(peers) + 1, 0, elite_count))
        self.assertEqual(forecast['p_abstain'], world.contest_probability(len(peers), 0, elite_count))
        self.assertAlmostEqual(forecast['marginal_pivotality'],
                               forecast['p_join'] - forecast['p_abstain'])
        self.assertGreater(forecast['p_join'], .9)
        self.assertLess(forecast['net'], 0., 'shared likely success is not full private credit')

    def test_zero_private_funding_cannot_purchase_security_or_concessions(self):
        world = ResistanceWorld(97)
        for person in world.living(society=0):
            transfer = max(0, person.food - 2)
            person.food -= transfer
            world.societies[0]['bank'] += transfer
            world.political_states[person.pid]['grievance'] = 1.
        before = world.inventory()
        guards = world._respond(0)
        self.assertEqual(guards, [])
        self.assertEqual(world.resistance_events[-1]['selected']['kind'], 'none')
        self.assertEqual(world.inventory(), before)
        for name in ('security_wages', 'repression_spending', 'concession_food'):
            self.assertEqual(world.resistance_metrics[name], 0)
        world.check()

    def test_extraction_is_conserved_real_transfer_with_exact_incidence(self):
        world = ResistanceWorld(97, ResistanceConfig(initial_food=12),
                                regimes=('hereditary',) * 3)
        before = world.inventory()
        food = {pid: p.food for pid, p in world.people.items()}
        world._extract(0)
        event = world.resistance_events[-1]
        plan = event['plan']
        self.assertEqual(plan['total'], sum(plan['payments'].values()))
        self.assertEqual(plan['total'], sum(plan['receipts'].values()))
        for pid, person in world.people.items():
            self.assertEqual(person.food - food[pid],
                             plan['receipts'].get(pid, 0) - plan['payments'].get(pid, 0))
        self.assertEqual(world.inventory(), before)
        self.assertGreater(plan['total'], 0)
        self.assertTrue(all(world.people[pid].food >= 2 for pid in plan['payments']))
        world.check()

    def test_contest_probability_is_numerically_finite_and_validated(self):
        for supporters in (0, .25, 1, 10, 1e154, 1e200, 1e308):
            value = ResistanceWorld.contest_probability(supporters, 3, 4)
            self.assertTrue(math.isfinite(value), supporters)
            self.assertGreaterEqual(value, 0.)
            self.assertLessEqual(value, 1.)
        for supporters in (-1, True, float('nan'), float('inf')):
            with self.subTest(supporters=supporters), self.assertRaises(ValueError):
                ResistanceWorld.contest_probability(supporters)
        for bad in (-1, True, .5, float('nan'), float('inf')):
            with self.subTest(guard=bad), self.assertRaises(ValueError):
                ResistanceWorld.contest_probability(3, bad)

    def test_zero_security_capacity_emits_no_contract_offers(self):
        world = ResistanceWorld(97, ResistanceConfig(security_capacity=0))
        world._respond(0)
        self.assertFalse(any(event['event'] == 'security_offer' for event in world.resistance_events))
        self.assertEqual(world.resistance_metrics['security_contracts'], 0)

    def test_public_participation_forecast_rejects_ineligible_actor(self):
        world = ResistanceWorld(97)
        ruler = world.societies[0]['controller']
        actor = next(p for p in world.living(society=0, adult=True) if p.pid != ruler)
        with self.assertRaises(ValueError):
            world.participation_incentive(ruler, 0)
        with self.assertRaises(ValueError):
            world.participation_incentive(actor.pid, 1)
        adult_age = actor.age
        actor.age = 0
        with self.assertRaises(ValueError):
            world.participation_incentive(actor.pid, 0)
        actor.age = adult_age
        actor.alive = False
        with self.assertRaises(ValueError):
            world.participation_incentive(actor.pid, 0)
        actor.alive = True
        with self.assertRaises(ValueError):
            world.participation_incentive(actor.pid, 0, loyal_security=len(world.living(society=0)))

    def test_every_constitution_can_be_installed_and_leader_only_is_not_regime_change(self):
        for destination in REGIMES:
            world = ResistanceWorld(97, ResistanceConfig(capture_strength=0., transition_cost=0),
                                    regimes=('hereditary',) * 3)
            ruler = world.societies[0]['controller']
            adults = [p for p in world.living(society=0, adult=True) if p.pid != ruler]
            if destination == 'neo_monarchy':
                coalition = [p.pid for p in adults if world.societies[0]['holdings'].get(p.pid, 0)]
                norm = 0.
            elif destination == 'resident_vote':
                coalition = [p.pid for p in adults[:4]]
                norm = 1.
            else:
                coalition = [adults[0].pid]
                norm = 0.
            for pid in coalition:
                world.political_states[pid]['resistance_norm'] = norm
            world.resistance_metrics['coalition_attempts'] = 1
            world.resistance_metrics['coalition_wins'] = 1
            before = world.inventory()
            self.assertTrue(world._replacement(0, coalition))
            self.assertEqual(world.societies[0]['regime'], destination)
            self.assertNotEqual(world.societies[0]['controller'], ruler)
            self.assertEqual(world.resistance_metrics['regime_changes'], int(destination != 'hereditary'))
            self.assertEqual(world.inventory(), before)
            installed = world.societies[0]['controller']
            world._choose_controller(0)
            self.assertEqual(world.societies[0]['controller'], installed)
            world.check()

    def test_political_aggregates_reconcile_to_independent_event_sums(self):
        world = ResistanceWorld(97, ResistanceConfig(horizon=21, initial_food=12,
            resistance_cost=0, resistance_benefit=12, resistance_norm_weight=3,
            transition_cost=0, trace=True))
        for _ in range(world.config.horizon):
            world.step()
        events, metrics = world.resistance_events, world.resistance_metrics
        by_kind = lambda name: [event for event in events if event['event'] == name]
        extraction = by_kind('extraction')
        participation = by_kind('participation')
        replacement = by_kind('replacement')
        contests = by_kind('coalition_contest')
        self.assertEqual(metrics['extraction_decisions'], len(extraction))
        self.assertEqual(metrics['extraction_food'], sum(e['plan']['total'] for e in extraction))
        self.assertEqual(metrics['targeted_extraction_food'],
                         sum(sum(e['plan']['discrimination'].values()) for e in extraction))
        self.assertEqual(metrics['participation_opportunities'], len(participation))
        self.assertEqual(metrics['participations'], sum(e['joined'] for e in participation))
        self.assertEqual(metrics['participation_food'], sum(e['cost'] for e in participation if e['joined']))
        self.assertEqual(metrics['coalition_attempts'], len(contests))
        self.assertEqual(metrics['coalition_wins'], sum(e['won'] for e in contests))
        self.assertEqual(metrics['replacements'], sum(e['installed'] for e in replacement))
        self.assertEqual(metrics['regime_changes'], sum(e.get('regime_changed', False) for e in replacement))
        self.assertEqual(metrics['elite_captures'], sum(e.get('elite_capture', False) for e in replacement))
        self.assertEqual(metrics['transition_food'], sum(e['transition_paid'] for e in replacement))
        self.assertEqual(metrics['extraction_food'], sum(s['extraction_food'] for s in world.resistance_societies))
        self.assertEqual(metrics['repression_spending'], sum(s['repression_spending'] for s in world.resistance_societies))
        self.assertEqual(metrics['transition_food'], sum(s['transition_food'] for s in world.resistance_societies))
        self.assertEqual(len(world.resistance_trajectories), world.config.horizon * 3)
        for row in world.rows:
            self.assertEqual(row['inventory'] + sum(row['outflows'].values()),
                             world.initial_inventory + row['growth'])

    def test_new_numeric_config_fields_reject_nonfinite_and_boolean_values(self):
        inherited = {field.name for field in fields(CoevolutionConfig)}
        default = ResistanceConfig()
        for field in fields(ResistanceConfig):
            if field.name in inherited:
                continue
            value = getattr(default, field.name)
            if type(value) is bool:
                bad_values = (0, 1, None)
            elif type(value) is int:
                bad_values = (-1, True, 1.5, float('nan'), float('inf'))
            elif type(value) is float:
                bad_values = (True, float('nan'), float('inf'), -float('inf'))
            else:
                continue
            for bad in bad_values:
                with self.subTest(field=field.name, bad=bad), self.assertRaises(ValueError):
                    replace(default, **{field.name: bad})

    def test_randomized_physical_demographic_and_trait_ledgers(self):
        chooser = Random(317)
        for seed in range(91, 103):
            config = ResistanceConfig(
                environment=chooser.choice(('abundant', 'constrained', 'scarce')),
                initial_food=chooser.randrange(0, 16),
                horizon=19, trace=True,
                extraction_cap=chooser.randrange(4),
                extraction_favoritism=chooser.choice((0., .25, .75, 1.)),
                resistance_cross_group=chooser.choice((0., .5, 1.)),
                security_capacity=chooser.randrange(5),
                exit_probability=chooser.choice((0., .1, 1.)),
                institutional_learning=chooser.choice((0., .1, 1.)),
            )
            rotation = seed % 3
            world = ResistanceWorld(seed, config, regimes=REGIMES[rotation:] + REGIMES[:rotation])
            for _ in range(config.horizon):
                world.step()
                world.check()
                self.assertEqual(world.initial_inventory + world.growth_total,
                                 world.inventory() + sum(world.outflows.values()))
                self.assertTrue(all(type(value) is int and value >= 0
                                    for value in world.outflows.values()))
                self.assertEqual(sum(s['initial_population'] + s['births'] - s['deaths']
                                     for s in world.societies), len(world.living()))
                self.assertEqual(world.initial_share_totals,
                                 [sum(s['holdings'].values()) for s in world.societies])
            report = world.report()
            self.assertEqual(report['ledger']['balance'], 0)
            self._assert_finite_tree(report)

    def _assert_finite_tree(self, value):
        if isinstance(value, dict):
            for child in value.values():
                self._assert_finite_tree(child)
        elif isinstance(value, (list, tuple)):
            for child in value:
                self._assert_finite_tree(child)
        elif isinstance(value, float):
            self.assertTrue(math.isfinite(value))


if __name__ == '__main__':
    unittest.main()
