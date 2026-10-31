"""Independent v0.9 implementation audit, not human-genetics validation.

These tests deliberately reconstruct accounting outside the engine and compare
matched counterfactuals rather than assuming a desired institutional ranking.
"""
from copy import deepcopy
from dataclasses import fields, replace
from fractions import Fraction
import math
from random import Random
import unittest

from institutional_lab.multilevel import REGIMES
from institutional_lab.resistance import ResistanceConfig, ResistanceWorld
from institutional_lab.social_genetics import (
    MAX_SOCIAL_SCALE, SOCIAL_LOCI, SocialGeneticsConfig, SocialGeneticsWorld,
)


class ConstantRandom:
    """A controlled single-action draw, not a world simulation RNG."""
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


class SocialGeneticsAuditTests(unittest.TestCase):
    def assert_conserved(self, world):
        world.check()
        report = world.report()
        ledger = report['ledger']
        self.assertEqual(ledger['initial'] + ledger['renewable_input'],
                         ledger['remaining'] + sum(ledger['outflows'].values()))
        self.assertEqual(ledger['balance'], 0)
        self.assertEqual(sum(s['initial_population'] + s['births'] - s['deaths']
                             for s in world.societies), len(world.living()))
        for index, society in enumerate(world.societies):
            self.assertEqual(society['initial_population'] + society['births'] -
                society['deaths'] + society['migration_in'] - society['migration_out'],
                len(world.living(society=index)))
        self.assertEqual([sum(s['holdings'].values()) for s in world.societies],
                         world.initial_share_totals)
        for loan in world.credits:
            self.assertEqual(loan['principal'], loan['outstanding'] +
                             loan['repaid'] + loan['written_off'])
        metrics = world.strategic_metrics
        self.assertEqual(metrics['credit_food'], metrics['credit_repaid'] +
            metrics['credit_defaulted'] + sum(loan['outstanding'] for loan in world.credits))
        self.assertEqual(metrics['treaty_escrow_posted'],
            metrics['treaty_escrow_returned'] + metrics['treaty_escrow_forfeited'] +
            sum(sum(treaty['escrow'].values()) for treaty in world.treaties))

    def test_disabled_layer_is_exact_v08_in_all_ecologies_and_inherited_streams(self):
        for environment in ('abundant', 'constrained', 'scarce'):
            for seed in (31, 83):
                with self.subTest(environment=environment, seed=seed):
                    config = SocialGeneticsConfig(social_genetics_enabled=False,
                        environment=environment, horizon=13, trace=True)
                    inherited = ResistanceConfig(**{
                        field.name: getattr(config, field.name)
                        for field in fields(ResistanceConfig)})
                    old, new = ResistanceWorld(seed, inherited), SocialGeneticsWorld(seed, config)
                    for _ in range(config.horizon):
                        old.step()
                        new.step()
                        for name, rng in vars(old).items():
                            if isinstance(rng, Random):
                                self.assertEqual(rng.getstate(), getattr(new, name).getstate(), name)
                        old_report, new_report = old.report(), new.report()
                        for key, value in old_report.items():
                            if key not in ('config', 'model', 'limits'):
                                self.assertEqual(value, new_report[key], key)

    def test_founder_genomes_are_not_generated_from_regime_identity_or_old_genomes(self):
        config = SocialGeneticsConfig()
        first = SocialGeneticsWorld(43, config)
        second = SocialGeneticsWorld(43, replace(config, identity_alignment='aligned'),
            regimes=REGIMES[1:] + REGIMES[:1], initial_override={'gene': 1, 'culture': 'D'},
            trait_override={'ingroup_help': 1, 'outgroup_hostility': 1})
        self.assertEqual(first.social_genomes, second.social_genomes)
        self.assertEqual(first.initial_political_states, second.initial_political_states)
        self.assertNotEqual(first.initial_identity_hash, second.initial_identity_hash)
        self.assertEqual(set(first.social_genomes), set(first.people))
        for genome in first.social_genomes.values():
            self.assertEqual(set(genome), set(SOCIAL_LOCI))
            self.assertTrue(all(type(value) is int and value in (0, 1)
                                for value in genome.values()))

    def test_replay_is_exact_for_all_new_and_inherited_histories(self):
        config = SocialGeneticsConfig(horizon=17, trace=True)
        first, second = SocialGeneticsWorld(107, config), SocialGeneticsWorld(107, config)
        for _ in range(config.horizon):
            first.step()
            second.step()
        self.assertEqual(first.report(), second.report())
        self.assert_conserved(first)
        self.assert_conserved(second)

    def test_all_new_numeric_fields_reject_nonfinite_and_boolean_inputs(self):
        inherited = {field.name for field in fields(ResistanceConfig)}
        defaults = SocialGeneticsConfig()
        for field in fields(SocialGeneticsConfig):
            if field.name in inherited:
                continue
            value = getattr(defaults, field.name)
            if type(value) is bool:
                invalid = (0, 1, None)
            elif type(value) is int:
                invalid = (-1, True, .5, float('nan'), float('inf'))
            elif type(value) is float:
                invalid = (True, float('nan'), float('inf'), -float('inf'))
            else:
                continue
            for bad in invalid:
                with self.subTest(field=field.name, bad=bad), self.assertRaises(ValueError):
                    replace(defaults, **{field.name: bad})

    def test_mutating_one_hidden_bit_without_audited_intervention_is_detected(self):
        world = SocialGeneticsWorld(89)
        world.social_genomes[0]['help'] ^= 1
        with self.assertRaises(RuntimeError):
            world.check()

    def test_aggregate_preserving_genotype_swaps_and_dead_parent_edits_are_detected(self):
        world = SocialGeneticsWorld(89)
        first = next(pid for pid, g in world.social_genomes.items() if g['help'] == 0)
        second = next(pid for pid, g in world.social_genomes.items() if g['help'] == 1)
        world.social_genomes[first]['help'], world.social_genomes[second]['help'] = 1, 0
        with self.assertRaises(RuntimeError):
            world.check()
        other = SocialGeneticsWorld(89)
        other._kill(other.people[0], 'audit_dead_parent')
        other.social_genomes[0]['help'] ^= 1
        with self.assertRaises(RuntimeError):
            other.check()

    def test_numerical_safety_bounds_reject_finite_overflow_values(self):
        for name in ('social_exploitation_strength', 'social_resistance_strength',
                     'social_state_transfer', 'social_state_cost',
                     'social_defense_cost', 'social_defense_units'):
            for value in (MAX_SOCIAL_SCALE + 1, 1e308):
                with self.subTest(field=name, value=value), self.assertRaises(ValueError):
                    SocialGeneticsConfig(**{name: value})
        world = SocialGeneticsWorld(91, SocialGeneticsConfig(
            social_exploitation_strength=MAX_SOCIAL_SCALE,
            social_resistance_strength=MAX_SOCIAL_SCALE,
            social_state_transfer=MAX_SOCIAL_SCALE),
            social_trait_override=dict.fromkeys(SOCIAL_LOCI, 1))
        actor, target = world.people[0], world.people[1]
        proposal = world._social_state_proposal(0, 'extraction', actor, target)
        self.assertTrue(all(math.isfinite(value) for value in world.social_policy_scores(0, proposal).values()))

    def test_inherited_cultural_learning_never_rewrites_social_genomes(self):
        config = SocialGeneticsConfig(attitude_learning=1., attitude_learning_rate=1.,
            ideology_innovation=1., resistance_social_learning=1.)
        world = SocialGeneticsWorld(61, config)
        before = deepcopy(world.social_genomes)
        for person in world.living(society=0):
            if person.pid != 0:
                world.people[0].food += person.food
                person.food = 0
        world.introduce_culture(0, attitudes=(1., 0., 1.), label='audit_learned_profile')
        world._learn_attitudes()
        world._contacts(0)
        world._learn_grievance(0)
        self.assertGreater(world.coevolution_metrics['cultural_copies'], 0)
        self.assertEqual(world.social_genomes, before)
        self.assert_conserved(world)

    def test_off_expression_and_zero_weight_make_all_new_bits_materially_neutral(self):
        for control in ({'social_expression': 'off'}, {'social_genetic_weight': 0.}):
            config = SocialGeneticsConfig(horizon=14, trace=True, **control)
            worlds = [SocialGeneticsWorld(73, config,
                social_trait_override={locus: value for locus in SOCIAL_LOCI}) for value in (0, 1)]
            for _ in range(config.horizon):
                for world in worlds:
                    world.step()
                    self.assert_conserved(world)
                first, second = [world.report() for world in worlds]
                for key in ResistanceWorld(73).report():
                    if key not in ('config', 'model', 'limits'):
                        self.assertEqual(first[key], second[key], (control, key))
                self.assertEqual(worlds[0].social_events, [])
                self.assertEqual(worlds[1].social_events, [])

    def test_neutral_origin_labels_do_not_change_actions_or_rng_draws(self):
        config = SocialGeneticsConfig(horizon=14, trace=True)
        plain, marked = SocialGeneticsWorld(127, config), SocialGeneticsWorld(127, config)
        marked.introduce_social_trait(0, 'help', marked.social_genomes[0]['help'], 'audit_origin')
        for _ in range(config.horizon):
            plain.step()
            marked.step()
            for key in ('individuals', 'societies', 'groups', 'ledger', 'social_genomes',
                        'social_events', 'social_metrics', 'resistance_events', 'strategic_events'):
                self.assertEqual(plain.report()[key], marked.report()[key], key)
            for name, rng in vars(plain).items():
                if isinstance(rng, Random):
                    self.assertEqual(rng.getstate(), getattr(marked, name).getstate(), name)
        markers = marked._social_origin_markers['audit_origin']['values']
        for event in marked.social_trait_events:
            if event['event'] == 'social_trait_birth':
                self.assertEqual(markers.get(event['pid'], 0),
                                 markers.get(event['sources']['help'], 0))

    def test_hidden_recipient_dispositions_do_not_change_observable_cue_or_decisions(self):
        config = SocialGeneticsConfig(social_recognition_error=0., social_expression='both')
        world = SocialGeneticsWorld(97, config, regimes=('hereditary',) * 3,
            social_trait_override={locus: 1 for locus in SOCIAL_LOCI})
        ruler = world.societies[0]['controller']
        target = next(p for p in world.living(society=0, adult=True) if p.pid != ruler)
        actor = world.people[ruler]
        proposal = world._social_state_proposal(0, 'extraction', actor, target)
        def snapshot():
            return (world.observable_social_marker(target.pid),
                world.recognized_social_match(actor.pid, target.pid),
                world.aid_probability(actor, target), world.theft_expected_net(actor, target),
                world.individual_resistance_incentive(actor.pid),
                world.social_policy_scores(0, proposal))
        before = snapshot()
        for locus in ('recognition', 'help', 'exploitation', 'resistance'):
            world.introduce_social_trait(target.pid, locus, 0, 'hidden_' + locus)
        self.assertEqual(before, snapshot())
        report = deepcopy(world.report())
        streams = {name: rng.getstate() for name, rng in vars(world).items()
                   if isinstance(rng, Random)}
        self.assertEqual(snapshot(), snapshot())
        self.assertEqual(world.report(), report)
        self.assertEqual(streams, {name: rng.getstate() for name, rng in vars(world).items()
                                   if isinstance(rng, Random)})
        self.assert_conserved(world)

    def controlled_aid_world(self, *, recognition=1, help_value=1, target_marker=1, **extra):
        config = SocialGeneticsConfig(aid_probability=0., verification_probability=0.,
            social_recognition_error=0., social_help_strength=1., **extra)
        world = SocialGeneticsWorld(149, config,
            social_trait_override={'loci': dict.fromkeys(SOCIAL_LOCI, 0),
                'individuals': {0: {'marker': 1, 'recognition': recognition, 'help': help_value},
                                1: {'marker': target_marker}}})
        target = world.people[1]
        world.societies[target.society]['bank'] += target.food
        target.food = 0
        return world

    def test_false_beard_receives_real_aid_but_recognition_help_and_matching_are_required(self):
        outcomes = []
        for kwargs in ({}, {'recognition': 0}, {'help_value': 0}, {'target_marker': 0}):
            world = self.controlled_aid_world(**kwargs)
            donor, target = world.people[0], world.people[1]
            self.assertEqual(world.social_genomes[target.pid]['help'], 0)
            before = world.inventory()
            food = donor.food
            world.conflict_rng = ConstantRandom(.25)
            outcomes.append(world._aid(donor, target))
            self.assertEqual(world.inventory(), before)
            self.assertEqual(food - donor.food, target.food)
            self.assert_conserved(world)
        self.assertEqual(outcomes, [True, False, False, False])

    def test_new_help_still_executes_when_the_older_coevolution_layer_is_disabled(self):
        world = self.controlled_aid_world(coevolution_enabled=False)
        donor, target = world.people[0], world.people[1]
        world.conflict_rng = ConstantRandom(.25)
        before = world.inventory()
        self.assertTrue(world._aid(donor, target))
        self.assertEqual(target.food, 2)
        self.assertEqual(world.social_metrics['individual_aid_food'], 2)
        self.assertEqual(world.inventory(), before)
        self.assertFalse(any(world.coevolution_metrics.values()))
        self.assert_conserved(world)

    def test_marker_matching_is_not_ancestry_matching_and_tag_mode_is_explicit(self):
        marker = self.controlled_aid_world()
        before = marker.aid_probability(marker.people[0], marker.people[1])
        marker.people[1].tag = marker.identities[1].ancestry = (marker.people[0].tag + 1) % 4
        self.assertEqual(marker.aid_probability(marker.people[0], marker.people[1]), before)
        self.assertTrue(marker.social_match(0, 1))
        tag = self.controlled_aid_world(social_assortment='tag')
        tag.people[1].tag = tag.identities[1].ancestry = (tag.people[0].tag + 1) % 4
        self.assertFalse(tag.social_match(0, 1))
        self.assertEqual(tag.aid_probability(tag.people[0], tag.people[1]), 0.)

    def test_exchanging_all_marker_colors_preserves_material_and_behavioral_trajectories(self):
        config = SocialGeneticsConfig(horizon=14, trace=True, social_mutation=.2,
                                     social_assortment='marker')
        first = SocialGeneticsWorld(151, config)
        inverse = {'individuals': {pid: {'marker': 1 - genome['marker']}
                                  for pid, genome in first.social_genomes.items()}}
        second = SocialGeneticsWorld(151, config, social_trait_override=inverse)
        for _ in range(config.horizon):
            first.step()
            second.step()
            for key in ('individuals', 'societies', 'groups', 'ledger', 'social_events',
                        'social_metrics', 'resistance_events', 'strategic_events'):
                self.assertEqual(first.report()[key], second.report()[key], key)
            for pid, genome in first.social_genomes.items():
                self.assertEqual(second.social_genomes[pid]['marker'], 1 - genome['marker'])
                for locus in SOCIAL_LOCI[1:]:
                    self.assertEqual(second.social_genomes[pid][locus], genome[locus])
            self.assert_conserved(first)
            self.assert_conserved(second)

    def test_exploitation_bit_can_cause_paid_theft_without_changing_physical_odds(self):
        config = SocialGeneticsConfig(social_expression='individual', social_recognition_error=0.,
            hostility_utility_scale=0., theft_amount=2, theft_cost=1, theft_penalty=1)
        low = SocialGeneticsWorld(101, config,
            social_trait_override={'loci': dict.fromkeys(SOCIAL_LOCI, 0),
                                  'individuals': {0: {'recognition': 1}, 1: {'marker': 1}}})
        high = deepcopy(low)
        high.introduce_social_trait(0, 'exploitation', 1, 'audit_exploitation')
        forecasts = [w.theft_expected_net(w.people[0], w.people[1]) for w in (low, high)]
        self.assertLess(forecasts[0][0], 0.)
        self.assertGreater(forecasts[1][0], 0.)
        self.assertEqual(forecasts[0][1:], forecasts[1][1:])
        outcomes = []
        for world in (low, high):
            before, actor_food, target_food = world.inventory(), world.people[0].food, world.people[1].food
            world.conflict_rng = ConstantRandom(.1)
            outcomes.append(world._theft(world.people[0], world.people[1]))
            paid = world.outflows['conflict_theft']
            self.assertEqual(world.inventory(), before - paid)
            self.assertEqual(world.people[0].food - actor_food,
                             target_food - world.people[1].food - paid)
            self.assert_conserved(world)
        self.assertEqual(outcomes, [False, True])

    def test_personal_resistance_purchases_defense_with_real_food_after_observed_loss(self):
        config = SocialGeneticsConfig(social_expression='individual', defense_investment=0,
            credit_enabled=False, treaty_mode='none', social_recognition_error=0.,
            social_resistance_strength=20.)
        low = SocialGeneticsWorld(131, config, social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        high = deepcopy(low)
        high.introduce_social_trait(0, 'resistance', 1, 'audit_resistance')
        for world in (low, high):
            world._social_personal_losses[0] = 2
        self.assertLess(low.individual_resistance_incentive(0)['net'], 0.)
        self.assertGreater(high.individual_resistance_incentive(0)['net'], 0.)
        for world in (low, high):
            before, food = world.inventory(), world.people[0].food
            world._prepare_defense()
            cost = world.social_metrics['individual_defense_food']
            self.assertEqual(world.inventory(), before - cost)
            self.assertEqual(world.people[0].food, food - cost)
            self.assert_conserved(world)
        self.assertEqual(low.social_metrics['individual_defense_purchases'], 0)
        self.assertEqual(high.social_metrics['individual_defense_purchases'], 1)
        self.assertGreater(low.theft_expected_net(low.people[1], low.people[0])[1],
                           high.theft_expected_net(high.people[1], high.people[0])[1])

    def test_state_resistance_changes_actual_paid_joining_not_contest_technology(self):
        config = SocialGeneticsConfig(social_expression='state', resistance_benefit=0.,
            resistance_norm_weight=0., social_resistance_strength=100., social_recognition_error=0.)
        low = SocialGeneticsWorld(157, config, social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        actor = next(p for p in low.living(society=0, adult=True)
                     if p.pid != low.societies[0]['controller'])
        high = deepcopy(low)
        high.introduce_social_trait(actor.pid, 'resistance', 1, 'audit_state_resistance')
        choices = []
        for world in (low, high):
            world.political_states[actor.pid]['last_burden'] = 2
            choice = world.participation_incentive(actor.pid, 0, peers=[])
            choices.append(choice)
            before, food = world.inventory(), world.people[actor.pid].food
            world.resistance_rng = ConstantRandom(.999999)
            world._mobilize(0, [])
            cost = world.resistance_metrics['participation_food']
            self.assertEqual(world.inventory(), before - cost)
            self.assertEqual(world.people[actor.pid].food, food - cost)
            self.assert_conserved(world)
        self.assertLess(choices[0]['net'], 0.)
        self.assertGreater(choices[1]['net'], 0.)
        for field in ('p_join', 'p_abstain', 'marginal_pivotality', 'cost'):
            self.assertEqual(choices[0][field], choices[1][field], field)
        self.assertEqual(low.resistance_metrics['participations'], 0)
        self.assertEqual(high.resistance_metrics['participations'], 1)

    def test_state_help_is_funded_and_a_false_beard_nonvoter_can_receive_it(self):
        config = SocialGeneticsConfig(social_expression='state', social_recognition_error=0.,
                                     social_help_strength=1.)
        world = SocialGeneticsWorld(167, config, regimes=('hereditary',) * 3,
                                   social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        ruler = world.societies[0]['controller']
        target = next(p for p in world.living(society=0, adult=True) if p.pid != ruler)
        for locus in ('marker', 'recognition', 'help'):
            world.introduce_social_trait(ruler, locus, 1, 'ruler_' + locus)
        world.introduce_social_trait(target.pid, 'marker', 1, 'target_marker')
        world.societies[0]['bank'] += target.food
        target.food = 0
        before, treasury = world.inventory(), world.societies[0]['bank']
        world._social_state_phase(0)
        self.assertEqual(world.social_metrics['state_help_food'], 2)
        self.assertEqual(target.food, 2)
        self.assertEqual(world.societies[0]['bank'], treasury - 3)
        self.assertEqual(world.inventory(), before - 1)
        decision = next(e for e in world.social_events if e['event'] == 'state_decision')
        self.assertEqual(decision['franchise'], [dict(pid=ruler, weight=1)])
        self.assertNotIn(target.pid, decision['scores'])
        self.assertEqual(world.social_genomes[target.pid]['help'], 0)
        self.assertTrue(any(e['event'] == 'funding' and e['purpose'] == 'social_help'
                            for e in world.strategic_events))
        self.assertEqual(world.strategic_metrics['treaty_escrow_posted'], 0)
        self.assert_conserved(world)

    def test_direct_state_calls_respect_off_channel_and_funding_incidence_includes_children(self):
        config = SocialGeneticsConfig(social_expression='individual')
        world = SocialGeneticsWorld(169, config, social_trait_override=dict.fromkeys(SOCIAL_LOCI, 1))
        actor, target = world.people[0], world.people[1]
        world.societies[0]['bank'] += target.food
        target.food = 0
        world.people[2].age = 0
        proposal = world._social_state_proposal(0, 'help', actor, target)
        self.assertIn(2, proposal['deltas'])
        self.assertAlmostEqual(sum(proposal['deltas'].values()), -proposal['cost'])
        scores = world.social_policy_scores(0, proposal)
        self.assertEqual(scores, {voter.pid: proposal['deltas'].get(voter.pid, 0.)
                                 for voter, _ in world.electorate(0)})
        before = deepcopy(world.report())
        world._social_state_phase(0)
        self.assertEqual(world.report(), before)

    def test_state_exploitation_requires_franchise_authorization_and_pays_administration(self):
        config = SocialGeneticsConfig(social_expression='state', social_recognition_error=0.)
        world = SocialGeneticsWorld(173, config, regimes=('hereditary',) * 3,
                                   social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        ruler = world.societies[0]['controller']
        world.introduce_social_trait(ruler, 'recognition', 1, 'ruler_recognition')
        world.introduce_social_trait(ruler, 'exploitation', 1, 'ruler_exploitation')
        for person in world.living(society=0):
            if person.pid != ruler:
                world.introduce_social_trait(person.pid, 'marker', 1, f'other_marker_{person.pid}')
        before = world.inventory()
        foods = {pid: p.food for pid, p in world.people.items()}
        world._social_state_phase(0)
        transfer = next(e for e in world.social_events if e['event'] == 'state_transfer')
        self.assertEqual(world.social_metrics['state_extraction_food'], 2)
        self.assertEqual(world.people[transfer['target']].food - foods[transfer['target']], -2)
        self.assertEqual(world.people[ruler].food - foods[ruler], 1)
        self.assertEqual(world.inventory(), before - 1)
        self.assertEqual(world.social_metrics['state_administration_food'], 1)
        self.assert_conserved(world)

    def test_unapproved_state_extraction_moves_no_food_and_nonvoters_have_no_ballot(self):
        config = SocialGeneticsConfig(social_expression='state', social_recognition_error=0.)
        world = SocialGeneticsWorld(179, config, regimes=('resident_vote',) * 3,
                                   social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        proposer = min(p.pid for p, weight in world.electorate(0) if weight > 0)
        world.introduce_social_trait(proposer, 'recognition', 1, 'proposer_recognition')
        world.introduce_social_trait(proposer, 'exploitation', 1, 'proposer_exploitation')
        for person in world.living(society=0):
            if person.pid != proposer:
                world.introduce_social_trait(person.pid, 'marker', 1, f'target_marker_{person.pid}')
        before = {pid: p.food for pid, p in world.people.items()}
        inventory = world.inventory()
        world._social_state_phase(0)
        decision = next(e for e in world.social_events if e['event'] == 'state_decision')
        self.assertFalse(decision['authorized'])
        self.assertEqual(world.social_metrics['state_authorized'], 0)
        self.assertEqual(world.social_metrics['state_administration_food'], 0)
        self.assertEqual(before, {pid: p.food for pid, p in world.people.items()})
        self.assertEqual(inventory, world.inventory())
        self.assertEqual(set(decision['scores']), {p.pid for p, _ in world.electorate(0)})
        self.assert_conserved(world)

    def test_birth_mutation_intervention_and_death_events_independently_rebuild_every_allele(self):
        config = SocialGeneticsConfig(environment='abundant', initial_food=20, horizon=18,
            raids_enabled=False, interpersonal_enabled=False, social_mutation=.35,
            social_linkage='unlinked')
        world = SocialGeneticsWorld(191, config)
        for locus in SOCIAL_LOCI:
            world.introduce_social_trait(0, locus, 1 - world.social_genomes[0][locus], 'audit_' + locus)
        for _ in range(config.horizon):
            world.step()
            events = world.social_trait_events
            births = [e for e in events if e['event'] == 'social_trait_birth']
            deaths = [e for e in events if e['event'] == 'social_trait_death']
            interventions = [e for e in events if e['event'] == 'social_trait_intervention']
            self.assertEqual(len(births), len({e['pid'] for e in births}))
            self.assertEqual(len(deaths), len({e['pid'] for e in deaths}))
            for event in births:
                for locus in SOCIAL_LOCI:
                    self.assertIn(event['sources'][locus], event['parents'])
                    self.assertEqual(event['inherited'][locus], world.social_genomes[event['sources'][locus]][locus])
                    self.assertEqual(event['genome'][locus], event['inherited'][locus] ^ int(locus in event['mutations']))
            for locus in SOCIAL_LOCI:
                ledger = world.social_trait_ledger[locus]
                for allele in (0, 1):
                    other = 1 - allele
                    initial = sum(g[locus] == allele for g in world.initial_social_genomes.values())
                    inherited = sum(e['inherited'][locus] == allele for e in births)
                    mutation_in = sum(e['inherited'][locus] == other and locus in e['mutations'] for e in births)
                    mutation_out = sum(e['inherited'][locus] == allele and locus in e['mutations'] for e in births)
                    death = sum(e['genome'][locus] == allele for e in deaths)
                    intervention_in = sum(e['locus'] == locus and e['old'] == other and e['new'] == allele for e in interventions)
                    intervention_out = sum(e['locus'] == locus and e['old'] == allele and e['new'] == other for e in interventions)
                    self.assertEqual(ledger[f'birth_inherited_{allele}'], inherited)
                    self.assertEqual(ledger[f'mutation_{other}_to_{allele}'], mutation_in)
                    self.assertEqual(ledger[f'mutation_{allele}_to_{other}'], mutation_out)
                    self.assertEqual(ledger[f'deaths_{allele}'], death)
                    self.assertEqual(ledger[f'intervention_{other}_to_{allele}'], intervention_in)
                    self.assertEqual(ledger[f'intervention_{allele}_to_{other}'], intervention_out)
                    live = sum(world.social_genomes[p.pid][locus] == allele for p in world.living())
                    self.assertEqual(live, initial + inherited + mutation_in - mutation_out - death + intervention_in - intervention_out)
            self.assert_conserved(world)
        self.assertTrue(births)
        self.assertTrue(deaths)
        self.assertGreater(world.social_metrics['mutations'], 0)

    def test_linkage_controls_parental_sources_and_mutation_is_a_separate_event(self):
        cases = {}
        for linkage, mutation in (('linked', 0.), ('unlinked', 0.), ('linked', 1.)):
            config = SocialGeneticsConfig(environment='abundant', initial_food=20, horizon=12,
                social_expression='off', raids_enabled=False, interpersonal_enabled=False,
                social_linkage=linkage, social_recombination=0., social_mutation=mutation)
            world = SocialGeneticsWorld(197, config)
            for _ in range(config.horizon):
                world.step()
            births = [e for e in world.social_trait_events if e['event'] == 'social_trait_birth']
            self.assertTrue(births)
            cases[(linkage, mutation)] = births
            for event in births:
                if linkage == 'linked':
                    self.assertEqual(len({event['sources'][locus] for locus in ('marker', 'recognition', 'help')}), 1)
                    self.assertEqual(event['bundle_crossovers'], [False, False])
                self.assertEqual(set(event['mutations']), set(SOCIAL_LOCI) if mutation else set())
                for locus in SOCIAL_LOCI:
                    self.assertEqual(event['genome'][locus], event['inherited'][locus] ^ int(mutation))
            self.assert_conserved(world)
        self.assertTrue(any(len({e['sources'][locus] for locus in ('marker', 'recognition', 'help')}) > 1
                            for e in cases[('unlinked', 0.)]))

    def test_price_terms_match_independent_exact_rational_reconstruction(self):
        config = SocialGeneticsConfig(environment='abundant', initial_food=20,
            social_mutation=.2, exit_probability=.8, exit_cost=0,
            institutional_authorization=False, ideology_raid_values=(10.,) * 4,
            casualty_probability=.3, opportunity_cost_weight=0.)
        world = SocialGeneticsWorld(211, config)
        for _ in range(16):
            before = {p.pid: (p.group, dict(world.social_genomes[p.pid])) for p in world.living()}
            birth_start = world.next_id
            world.step()
            n, m = len(before), len(world.living())
            rows = world.social_selection_decomposition[-len(SOCIAL_LOCI):]
            if not n or not m:
                self.assertTrue(all(row['residual'] is None for row in rows))
                continue
            credits = {pid: 2 * int(world.people[pid].alive) for pid in before}
            for child in world.people.values():
                if child.pid >= birth_start:
                    for parent in child.parents:
                        credits[parent] += 1
            self.assertEqual(sum(credits.values()), 2 * m)
            groups = {group for group, _ in before.values()}
            for row in rows:
                locus = row['locus']
                old = Fraction(sum(g[locus] for _, g in before.values()), n)
                new = Fraction(sum(world.social_genomes[p.pid][locus] for p in world.living()), m)
                transmitted = Fraction(sum(credits[pid] * g[locus] for pid, (_, g) in before.items()), 2 * m)
                mean_w, between = Fraction(m, n), Fraction(0)
                for group in groups:
                    ids = [pid for pid, (g, _) in before.items() if g == group]
                    group_z = Fraction(sum(before[pid][1][locus] for pid in ids), len(ids))
                    group_w = Fraction(sum(credits[pid] for pid in ids), 2 * len(ids))
                    between += Fraction(len(ids), n) * (group_z - old) * (group_w - mean_w) / mean_w
                selection = transmitted - old
                self.assertAlmostEqual(row['selection'], float(selection), places=12)
                self.assertAlmostEqual(row['between'], float(between), places=12)
                self.assertAlmostEqual(row['within'], float(selection - between), places=12)
                self.assertAlmostEqual(row['transmission'], float(new - transmitted), places=12)
                self.assertAlmostEqual(row['survival_selection'] + row['reproduction_selection'], row['selection'], places=12)
                self.assertAlmostEqual(row['sampling_transmission'] + row['mutation_transmission'], row['transmission'], places=12)
                self.assertAlmostEqual(row['residual'], 0., places=12)
            self.assert_conserved(world)

    def test_repeated_death_is_counted_once_and_extinction_frequency_is_undefined(self):
        world = SocialGeneticsWorld(223)
        world.introduce_social_trait(0, 'help', world.social_genomes[0]['help'], 'doomed_origin')
        before = {p.pid: dict(group=p.group, genome=dict(world.social_genomes[p.pid])) for p in world.living()}
        birth_start = world.next_id
        people = list(world.living())
        for person in people:
            world._kill(person, 'audit_extinction')
            world._kill(person, 'audit_repeated_death')
        world._social_selection(before, birth_start)
        self.assertEqual(world.social_metrics['deaths'], len(people))
        events = [e for e in world.social_trait_events if e['event'] == 'social_trait_death']
        self.assertEqual(len(events), len(people))
        for row in world.social_selection_decomposition:
            self.assertIsNone(row['after_mean'])
            self.assertIsNone(row['selection'])
            self.assertIsNone(row['transmission'])
            self.assertEqual(row['undefined_reason'], 'extinction')
        outcome = world.report()['social_introduction_outcomes'][0]
        self.assertEqual(outcome['marker_mass'], 0)
        self.assertIsNone(outcome['marker_frequency'])
        self.assert_conserved(world)

    def test_migration_only_changes_local_membership_not_global_allele_selection(self):
        world = SocialGeneticsWorld(227)
        before = {p.pid: dict(group=p.group, genome=dict(world.social_genomes[p.pid])) for p in world.living()}
        person = world.people[0]
        previous = person.society
        person.group, person.society = 2, world.groups[2]['society']
        world.societies[previous]['migration_out'] += 1
        world.societies[person.society]['migration_in'] += 1
        world._social_selection(before, world.next_id)
        for row in world.social_selection_decomposition:
            self.assertEqual(row['before_mean'], row['after_mean'])
            for term in ('selection', 'within', 'between', 'transmission', 'residual'):
                self.assertEqual(row[term], 0.)
        self.assert_conserved(world)


if __name__ == '__main__':
    unittest.main()
