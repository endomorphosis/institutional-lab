"""v0.9 mechanism contracts, not evidence about real human genetic traits."""
from copy import deepcopy
from dataclasses import fields, replace
import unittest

from institutional_lab.multilevel import Person, REGIMES
from institutional_lab.resistance import ResistanceConfig, ResistanceWorld
from institutional_lab.social_genetics import SOCIAL_LOCI, SocialGeneticsConfig, SocialGeneticsWorld


class ConstantDraw:
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


class SocialGeneticsTests(unittest.TestCase):
    def world(self, **kwargs):
        return SocialGeneticsWorld(17, SocialGeneticsConfig(**kwargs))

    def zero_world(self, **kwargs):
        return SocialGeneticsWorld(17, SocialGeneticsConfig(**kwargs),
            social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))

    def set_allele(self, world, pid, locus, value):
        return world.introduce_social_trait(pid, locus, value,
            label=f'{pid}/{locus}/{len(world.social_introductions)}')

    def test_config_and_override_validation(self):
        for options in ({'social_expression': 'ethnic_destiny'}, {'social_linkage': 'guaranteed'},
                        {'social_assortment': 'race'}, {'social_recombination': .6},
                        {'social_recognition_error': -1}, {'social_help_strength': 2},
                        {'social_defense_cost': 0}, {'social_state_cost': False}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                SocialGeneticsConfig(**options)
        for override in ([], {'unknown': 1}, {'marker': True}, {'individuals': {999: {'help': 1}}}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                SocialGeneticsWorld(social_trait_override=override)

    def test_expression_off_and_zero_weight_have_exact_v08_physics(self):
        for options in ({'social_expression': 'off'}, {'social_genetic_weight': 0.}):
            config = SocialGeneticsConfig(horizon=15, trace=True, **options)
            base = ResistanceConfig(**{field.name: getattr(config, field.name) for field in fields(ResistanceConfig)})
            old, new = ResistanceWorld(4, base), SocialGeneticsWorld(4, config)
            for _ in range(config.horizon):
                old.step(); new.step()
            for key, value in old.report().items():
                if key not in ('model', 'config', 'limits'):
                    self.assertEqual(value, new.report()[key], key)
            self.assertEqual(new.social_metrics['state_authorized'], 0)
            self.assertEqual(new.social_metrics['individual_aid_choices'], 0)
            self.assertEqual(new.social_metrics['births'], sum(s['births'] for s in new.societies))

    def test_falsebeard_and_truebeard_are_observationally_equal(self):
        world = self.zero_world(social_recognition_error=0., social_help_strength=1.,
            aid_probability=0., verification_probability=0.)
        actor, target = world.people[0], world.people[1]
        for locus in ('marker', 'recognition', 'help'):
            self.set_allele(world, actor.pid, locus, 1)
        self.set_allele(world, target.pid, 'marker', 1)
        probability = world.aid_probability(actor, target)
        self.assertEqual(probability, 1.)
        self.assertEqual(world.social_genomes[target.pid]['help'], 0)
        for locus in ('help', 'exploitation', 'resistance', 'recognition'):
            self.set_allele(world, target.pid, locus, 1)
            self.assertEqual(probability, world.aid_probability(actor, target))
        self.set_allele(world, target.pid, 'help', 0)
        # Actual food is conserved; no target helpfulness check can reject the beard.
        actor.food += target.food; target.food = 0
        inventory = world.inventory()
        world.conflict_rng = ConstantDraw(0.)
        self.assertTrue(world._aid(actor, target))
        self.assertEqual(world.inventory(), inventory)
        self.assertGreater(target.food, 0)
        world.check()

    def test_help_still_expresses_when_legacy_coevolution_is_disabled(self):
        world = self.zero_world(coevolution_enabled=False, aid_probability=0.,
            verification_probability=0., social_recognition_error=0., social_help_strength=1.)
        actor, target = world.people[0], world.people[1]
        for locus in ('marker', 'recognition', 'help'):
            self.set_allele(world, actor.pid, locus, 1)
        self.set_allele(world, target.pid, 'marker', 1)
        actor.food += target.food; target.food = 0
        world.conflict_rng = ConstantDraw(0.)
        self.assertTrue(world._aid(actor, target))
        self.assertEqual(world.social_metrics['individual_aid_food'], world.config.aid_amount)
        world.check()

    def test_recognition_error_and_recognition_locus_are_distinct_gates(self):
        world = self.zero_world(aid_probability=0., social_recognition_error=0.)
        actor, target = world.people[0], world.people[1]
        for locus in ('help', 'recognition'):
            self.set_allele(world, actor.pid, locus, 1)
        self.assertEqual(world.aid_probability(actor, target), .5)
        world.config = replace(world.config, social_recognition_error=1.)
        self.assertEqual(world.aid_probability(actor, target), 0.)
        self.set_allele(world, target.pid, 'marker', 1)
        self.assertEqual(world.aid_probability(actor, target), .5)
        self.set_allele(world, actor.pid, 'recognition', 0)
        self.assertEqual(world.aid_probability(actor, target), 0.)

    def test_marker_tag_and_pedigree_are_not_interchangeable(self):
        world = self.zero_world(social_recognition_error=0.)
        actor = world.people[0]
        target = next(p for p in world.living() if p.tag != actor.tag)
        self.assertTrue(world.social_match(actor.pid, target.pid))
        world.config = replace(world.config, social_assortment='tag')
        self.assertFalse(world.social_match(actor.pid, target.pid))
        world.config = replace(world.config, social_assortment='kin')
        self.assertFalse(world.social_match(actor.pid, target.pid))
        # Genealogical recognition fixture, not an inference from shared ancestry.
        target.parents = (actor.pid,)
        self.assertTrue(world.social_match(actor.pid, target.pid))

    def test_exploitation_reads_actor_disposition_and_target_public_cue_only(self):
        world = self.zero_world(social_recognition_error=0.)
        actor, target = world.people[0], world.people[1]
        self.set_allele(world, actor.pid, 'recognition', 1)
        self.set_allele(world, target.pid, 'marker', 1)
        baseline = world.theft_expected_net(actor, target)
        self.set_allele(world, actor.pid, 'exploitation', 1)
        preferred = world.theft_expected_net(actor, target)
        self.assertAlmostEqual(preferred[0] - baseline[0], world.config.social_exploitation_strength)
        self.assertEqual(preferred[1:], baseline[1:])
        before = deepcopy(world.social_genomes[target.pid])
        for locus in SOCIAL_LOCI:
            world.social_genomes[target.pid][locus] ^= 1
        self.assertEqual(preferred, world.theft_expected_net(actor, target))
        world.social_genomes[target.pid] = before
        world.check()

    def test_state_help_is_paid_and_authorized_by_actual_person(self):
        world = SocialGeneticsWorld(7, SocialGeneticsConfig(social_recognition_error=0.),
            regimes=('hereditary',) * 3, social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        ruler = world.societies[0]['controller']
        target = next(p for p in world.living(society=0) if p.pid != ruler)
        for locus in ('marker', 'recognition', 'help'):
            self.set_allele(world, ruler, locus, 1)
        self.set_allele(world, target.pid, 'marker', 1)
        world.societies[0]['bank'] += target.food; target.food = 0
        inventory = world.inventory()
        world._social_state_phase(0)
        self.assertEqual(world.social_metrics['state_help_food'], 2)
        self.assertEqual(world.social_metrics['state_authorized'], 1)
        self.assertEqual(world.inventory(), inventory - world.config.social_state_cost)
        event = next(e for e in world.social_events if e['event'] == 'state_decision')
        self.assertEqual(event['franchise'], [dict(pid=ruler, weight=1)])
        self.assertEqual(sum(event['proposal']['deltas'].values()), -world.config.social_state_cost)
        from institutional_lab.strategic_experiments import _distribution_and_agency
        _distribution_and_agency(world.report())
        world.check()

    def test_state_exploitation_changes_real_choice_and_cannot_bypass_franchise(self):
        config = SocialGeneticsConfig(social_recognition_error=0., social_expression='state')
        first = SocialGeneticsWorld(7, config, regimes=('hereditary',) * 3,
            social_trait_override=dict.fromkeys(SOCIAL_LOCI, 0))
        ruler = first.societies[0]['controller']
        target = next(p for p in first.living(society=0) if p.pid != ruler)
        self.set_allele(first, ruler, 'marker', 1)
        self.set_allele(first, ruler, 'recognition', 1)
        self.set_allele(first, target.pid, 'exploitation', 1)
        first._social_state_phase(0)
        self.assertEqual(first.social_metrics['state_extraction_food'], 0)
        self.set_allele(first, ruler, 'exploitation', 1)
        before = first.inventory()
        first._social_state_phase(0)
        self.assertEqual(first.social_metrics['state_extraction_food'], 2)
        self.assertEqual(first.inventory(), before - config.social_state_cost)
        first.check()

    def test_state_channel_off_does_not_execute_direct_phase(self):
        world = self.world(social_expression='individual')
        before = world.report()
        world._social_state_phase(0)
        self.assertEqual(before, world.report())

    def test_resistance_is_burden_conditioned_marginal_and_costly(self):
        world = self.zero_world(social_recognition_error=0.)
        ruler = world.societies[0]['controller']
        actor = next(p for p in world.living(society=0, adult=True) if p.pid != ruler)
        before = world.participation_incentive(actor.pid, 0, peers=[])
        self.set_allele(world, actor.pid, 'resistance', 1)
        no_burden = world.participation_incentive(actor.pid, 0, peers=[])
        self.assertEqual(no_burden['net'], before['net'])
        world.political_states[actor.pid]['last_burden'] = 2
        exposed = world.participation_incentive(actor.pid, 0, peers=[])
        self.assertAlmostEqual(exposed['net'] - before['net'],
            exposed['marginal_pivotality'] * world.config.social_resistance_strength)
        self.assertEqual(exposed['cost'], before['cost'])
        self.assertLess(exposed['p_join'], 1.)
        actor.food = 2  # Insolvency affects affordability even at high preference.
        self.assertFalse(world.participation_incentive(actor.pid, 0, peers=[])['affordable'])

    def test_individual_resistance_requires_paid_defense_and_observed_loss(self):
        world = self.zero_world(social_recognition_error=0., defense_investment=0,
            credit_enabled=False, treaty_mode='none', social_resistance_strength=20.)
        actor = world.people[0]
        self.set_allele(world, actor.pid, 'resistance', 1)
        self.assertLess(world.individual_resistance_incentive(actor.pid)['net'], 0)
        world._social_personal_losses[actor.pid] = 2
        self.assertGreater(world.individual_resistance_incentive(actor.pid)['net'], 0)
        before = world.inventory()
        world._prepare_defense()
        self.assertEqual(world.social_metrics['individual_defense_purchases'], 1)
        self.assertEqual(world.inventory(), before - world.config.social_defense_cost)
        probability = world.theft_expected_net(world.people[1], actor)[1]
        self.assertGreater(probability, 0.)
        self.assertLess(probability, .5)
        world.check()

    def test_matching_peer_burden_not_exploiter_identity_drives_resistance(self):
        world = self.zero_world(social_recognition_error=0.)
        ruler = world.societies[0]['controller']
        actor, peer = [p for p in world.living(society=0) if p.pid != ruler][:2]
        self.set_allele(world, actor.pid, 'recognition', 1)
        self.set_allele(world, actor.pid, 'resistance', 1)
        world.political_states[peer.pid]['last_burden'] = 2
        observed = world.participation_incentive(actor.pid, 0, peers=[peer.pid])
        self.assertGreater(observed['social_resistance_increment'], 0)
        # Actor can resist an in-marker exploiter; actor does not observe its genome.
        self.set_allele(world, ruler, 'exploitation', 1)
        self.assertEqual(observed, world.participation_incentive(actor.pid, 0, peers=[peer.pid]))
        self.set_allele(world, peer.pid, 'marker', 1)
        self.assertEqual(world.participation_incentive(actor.pid, 0, peers=[peer.pid])['social_resistance_increment'], 0)

    def test_inheritance_linkage_and_mutation_sources_are_reconstructible(self):
        for linkage, rate in (('linked', 0.), ('unlinked', .5)):
            world = self.world(social_linkage=linkage, social_recombination=rate,
                social_mutation=1., horizon=12, initial_food=12)
            for _ in range(12):
                world.step()
            births = [e for e in world.social_trait_events if e['event'] == 'social_trait_birth']
            self.assertTrue(births)
            for birth in births:
                for locus in SOCIAL_LOCI:
                    self.assertIn(birth['sources'][locus], birth['parents'])
                    parent = birth['sources'][locus]
                    self.assertEqual(birth['inherited'][locus], world.social_genomes[parent][locus])
                    self.assertEqual(birth['genome'][locus], 1 - birth['inherited'][locus])
                if linkage == 'linked':
                    self.assertEqual(len({birth['sources'][x] for x in ('marker', 'recognition', 'help')}), 1)
            self.assertEqual(world.social_metrics['mutations'], len(births) * len(SOCIAL_LOCI))
            for row in world.social_selection_decomposition:
                if row['residual'] is not None:
                    self.assertLess(abs(row['residual']), 1e-10)
            world.check()

    def test_neutral_introduction_marker_is_not_an_allele_or_pedigree_count(self):
        world = self.zero_world(social_expression='off', social_mutation=1., initial_food=12)
        intro = world.introduce_social_trait(0, 'help', 0, 'neutral')
        self.assertTrue(intro['neutral'])
        self.assertEqual(world.social_introduction_trajectories[0]['marker_mass'], 1)
        for _ in range(8):
            world.step()
        origins = world._social_origin_markers['neutral']['values']
        for event in world.social_trait_events:
            if event['event'] == 'social_trait_birth':
                self.assertEqual(origins[event['pid']], origins.get(event['sources']['help'], 0))
        world.check()

    def test_same_count_genome_swap_is_detected(self):
        world = self.world()
        a = next(pid for pid, g in world.social_genomes.items() if g['help'] == 0)
        b = next(pid for pid, g in world.social_genomes.items() if g['help'] == 1)
        world.social_genomes[a]['help'], world.social_genomes[b]['help'] = 1, 0
        with self.assertRaises(RuntimeError):
            world.check()


if __name__ == '__main__':
    unittest.main()
