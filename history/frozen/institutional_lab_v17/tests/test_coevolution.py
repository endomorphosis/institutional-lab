"""Mechanism tests, not evidence about human heritability or regime superiority."""
from dataclasses import fields, replace
import unittest

from institutional_lab.coevolution import ATTITUDES, LOCI, CoevolutionConfig, CoevolutionWorld, run
from institutional_lab.multilevel import REGIMES
from institutional_lab.strategic import StrategicConfig, StrategicWorld


class CoevolutionTests(unittest.TestCase):
    def world(self, seed=4, **kwargs):
        return CoevolutionWorld(seed, CoevolutionConfig(**kwargs))

    def test_config_validation(self):
        for kwargs in ({'coevolution_enabled': 1}, {'trait_mutation': -1},
            {'trait_genetic_weight': .8}, {'trait_genetic_weight': float('nan')},
            {'attitude_learning_rate': True}, {'signal_linkage': 'ethnicity'},
            {'signal_recombination': .6}, {'hostility_utility_scale': -1},
            {'ideology_attitudes': ((0, 0, 0),)}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                CoevolutionConfig(**kwargs)
        CoevolutionConfig(trait_genetic_weight=0)
        for override in ([], 0, False, '', {'unknown': 1}, {'loci': []}, {'signal': True}, {'individuals': {99: {'signal': 1}}}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                CoevolutionWorld(trait_override=override)

    def test_disabled_exact_legacy_including_rng_states(self):
        config = CoevolutionConfig(coevolution_enabled=False, horizon=16, trace=True)
        old_config = StrategicConfig(**{f.name: getattr(config, f.name) for f in fields(StrategicConfig)})
        old, new = StrategicWorld(9, old_config), CoevolutionWorld(9, config)
        for _ in range(config.horizon):
            old.step()
            new.step()
            for name in ('rng', 'conflict_rng', 'strategic_rng'):
                self.assertEqual(getattr(old, name).getstate(), getattr(new, name).getstate(), name)
        a, b = old.report(), new.report()
        for key in a:
            if key not in ('config', 'model', 'limits'):
                self.assertEqual(a[key], b[key], key)
        self.assertFalse(any(b['coevolution_metrics'].values()))
        self.assertEqual(b['trait_events'], [])

    def test_initial_genomes_not_derived_from_regime_or_identity(self):
        config = CoevolutionConfig()
        a = CoevolutionWorld(3, config)
        for regimes in (REGIMES[1:] + REGIMES[:1], ('hereditary',) * 3):
            b = CoevolutionWorld(3, replace(config, identity_alignment='aligned'), regimes=regimes)
            self.assertEqual(a.initial_state_hash, b.initial_state_hash)
            self.assertEqual(a.initial_trait_hash, b.initial_trait_hash)
            self.assertEqual(a.genomes, b.genomes)
        self.assertNotEqual(a.initial_identity_hash, b.initial_identity_hash)

    def test_weights_have_neutral_remainder_and_separate_channels(self):
        world = self.world(trait_genetic_weight=1, trait_cultural_weight=0, trait_environment_weight=0)
        self.assertEqual(world.phenotype(0), {x: world.genomes[0][x] for x in ATTITUDES})
        world.config = replace(world.config, trait_genetic_weight=0)
        self.assertEqual(world.phenotype(0), dict.fromkeys(ATTITUDES, .5))
        before = world.phenotype(0)
        world.introduce_trait(0, 'ingroup_help', 1 - world.genomes[0]['ingroup_help'])
        self.assertEqual(before, world.phenotype(0))

    def test_genetic_knockout_identical_physical_trajectories(self):
        config = CoevolutionConfig(trait_genetic_weight=0, horizon=14)
        a, b = CoevolutionWorld(5, config), CoevolutionWorld(5, config)
        b.introduce_trait(0, 'outgroup_hostility', 1 - b.genomes[0]['outgroup_hostility'])
        for _ in range(config.horizon):
            a.step(); b.step()
        for key in ('individuals', 'societies', 'groups', 'ledger', 'identities', 'conflict_events', 'strategic_events'):
            self.assertEqual(a.report()[key], b.report()[key], key)
        self.assertEqual(a.coevolution_metrics['genetic_expression_l1'], 0)

    def test_no_target_genotype_reading(self):
        world = self.world()
        donor, target = world.people[0], world.people[1]
        aid, verification = world.aid_probability(donor, target), world.verification_probability(donor)
        work = world.expected_work_components(target)
        theft = world.theft_expected_net(donor, target)
        for locus in LOCI:
            world.genomes[target.pid][locus] = 1 - world.genomes[target.pid][locus]
        self.assertEqual(aid, world.aid_probability(donor, target))
        self.assertEqual(verification, world.verification_probability(donor))
        self.assertEqual(work, world.expected_work_components(target))
        self.assertEqual(theft, world.theft_expected_net(donor, target))

    def test_own_alleles_cause_distinct_behavior(self):
        c = CoevolutionConfig(trait_genetic_weight=1, trait_cultural_weight=0, trait_environment_weight=0,
            verification_probability=1, ideology_preferences_enabled=False)
        w = CoevolutionWorld(3, c, trait_override={l: 0 for l in LOCI})
        a, b = w.people[0], w.people[1]
        for axis in ('ancestry', 'ideology', 'organization'):
            setattr(w.identities[b.pid], axis, (getattr(w.identities[a.pid], axis) + 1) % 4)
        # Keep inherited ancestry/tag consistency while changing a synthetic label.
        b.tag = w.identities[b.pid].ancestry
        aid = w.aid_probability(a, b)
        theft = w.theft_expected_net(a, b)[0]
        w.introduce_trait(0, 'ingroup_help', 1, 'help')
        self.assertLess(w.aid_probability(a, b), aid)
        self.assertEqual(w.theft_expected_net(a, b)[0], theft)
        w.introduce_trait(0, 'outgroup_hostility', 1, 'hostility')
        self.assertGreater(w.theft_expected_net(a, b)[0], theft)
        self.assertEqual(w.verification_probability(a), 0)
        w.introduce_trait(0, 'verification', 1, 'verification')
        self.assertEqual(w.verification_probability(a), 1)

    def test_outgroup_raid_premium_requires_dissimilarity(self):
        world = self.world(trait_genetic_weight=1, trait_cultural_weight=0, trait_environment_weight=0)
        for pid in world.genomes:
            world.genomes[pid]['outgroup_hostility'] = 1
            world.identities[pid].ancestry = world.identities[pid].ideology = world.identities[pid].organization = 0
        party = world.living(group=0, adult=True)[:3]
        forecast = world.forecast_raid(party, 2)
        legacy = StrategicWorld.raid_utilities(world, party, forecast)
        self.assertEqual(world.raid_utilities(party, forecast), legacy)
        for person in world.living(group=2):
            world.identities[person.pid].ancestry = world.identities[person.pid].ideology = world.identities[person.pid].organization = 1
        actual = world.raid_utilities(party, forecast)
        self.assertTrue(all(actual[p.pid] > legacy[p.pid] for p in party))

    def test_culture_changes_behavior_without_genetic_change(self):
        world = self.world(trait_genetic_weight=0, trait_cultural_weight=1, trait_environment_weight=0,
                           ideology_preferences_enabled=False)
        genome = {pid: dict(x) for pid, x in world.genomes.items()}
        before = world.phenotype(0)
        world.introduce_culture(0, attitudes=(1, 1, 1), ideology=3, label='c')
        self.assertEqual(world.phenotype(0), dict.fromkeys(ATTITUDES, 1))
        self.assertNotEqual(world.phenotype(0), before)
        self.assertEqual(genome, world.genomes)

    def test_exact_event_ledgers_births_deaths_mutations(self):
        r = run(0, CoevolutionConfig(environment='abundant', horizon=18, initial_food=12,
            trait_mutation=1, raids_enabled=False, interpersonal_enabled=False))
        births = [e for e in r['trait_events'] if e['event'] == 'trait_birth']
        deaths = [e for e in r['trait_events'] if e['event'] == 'trait_death']
        self.assertGreater(len(births), 0)
        self.assertGreater(len(deaths), 0)
        for locus in LOCI:
            ledger = r['trait_ledger'][locus]
            self.assertEqual(ledger['birth_inherited_0'] + ledger['birth_inherited_1'], len(births))
            self.assertEqual(ledger['mutation_0_to_1'] + ledger['mutation_1_to_0'], len(births))
            for e in births:
                self.assertIn(e['sources'][locus], e['parents'])
                self.assertEqual(e['genome'][locus], 1 - e['inherited'][locus])
            self.assertEqual(ledger['deaths_0'] + ledger['deaths_1'], len(deaths))
            ones = r['initial_trait_counts'][locus]['1'] + ledger['birth_inherited_1'] + ledger['mutation_0_to_1'] - ledger['mutation_1_to_0'] - ledger['deaths_1']
            self.assertEqual(ones, r['trait_counts'][locus]['1'])
        self.assertEqual(r['ledger']['balance'], 0)

    def test_tight_linkage_and_recombination_are_declared(self):
        base = CoevolutionConfig(initial_food=18, horizon=8, trait_mutation=0, signal_linkage='tight',
            raids_enabled=False, interpersonal_enabled=False, credit_enabled=False)
        override = {'individuals': {pid: {'signal': pid % 2, 'signal_help': pid % 2} for pid in range(36)}}
        tight = run(2, base, trait_override=override)
        recombined = run(2, replace(base, signal_linkage='recombining'), trait_override=override)
        births = [e for e in tight['trait_events'] if e['event'] == 'trait_birth']
        self.assertGreater(len(births), 0)
        self.assertTrue(all(e['sources']['signal'] == e['sources']['signal_help'] for e in births))
        self.assertTrue(all(g['signal'] == g['signal_help'] for g in tight['genomes'].values()))
        self.assertTrue(any(g['signal'] != g['signal_help'] for g in recombined['genomes'].values()))

    def test_neutral_origin_marker_no_ecological_advantage(self):
        config = CoevolutionConfig(initial_food=12, horizon=10)
        a, b = CoevolutionWorld(2, config), CoevolutionWorld(2, config)
        b.introduce_trait(0, 'ingroup_help', b.genomes[0]['ingroup_help'], 'neutral')
        b.introduce_culture(1, attitudes=(.5, .5, .5), label='neutral_culture')
        self.assertEqual(b.introduction_trajectories[0]['marker_mass'], 1)
        self.assertEqual(b.introduction_trajectories[0]['focal_group_marker_frequency'], 1 / 6)
        for _ in range(config.horizon):
            a.step(); b.step()
        for key in ('individuals', 'ledger', 'conflict_events', 'strategic_events', 'genomes', 'attitudes'):
            self.assertEqual(a.report()[key], b.report()[key], key)
        marker = b._genetic_markers['neutral']['values']
        for event in b.trait_events:
            if event['event'] == 'trait_birth':
                self.assertEqual(marker.get(event['pid'], 0), marker.get(event['sources']['ingroup_help'], 0))

    def test_price_decomposition_not_persistence_claim(self):
        r = run(2, CoevolutionConfig(horizon=18, initial_food=12))
        for row in r['selection_decomposition']:
            if row['residual'] is None:
                self.assertIsNotNone(row['undefined_reason'])
                continue
            self.assertAlmostEqual(row['selection'], row['within'] + row['between'])
            self.assertAlmostEqual(row['selection'], row['survival_selection'] + row['reproduction_selection'])
            self.assertAlmostEqual(row['transmission'], row['sampling_transmission'] + row['mutation_transmission'])
            self.assertAlmostEqual(row['after_mean'] - row['before_mean'], row['selection'] + row['transmission'])
            self.assertAlmostEqual(row['residual'], 0)
        self.assertTrue(all('matured_offspring' in item and 'descendant_share' in item for item in r['lineage_success']))

    def test_combat_death_and_illegal_edit_detection(self):
        world = self.world()
        world._kill(world.people[0], 'test')
        world.check()
        self.assertEqual(world.coevolution_metrics['trait_deaths'], 1)
        world.genomes[1]['ingroup_help'] = 1 - world.genomes[1]['ingroup_help']
        with self.assertRaises(RuntimeError):
            world.check()


if __name__ == '__main__':
    unittest.main()
