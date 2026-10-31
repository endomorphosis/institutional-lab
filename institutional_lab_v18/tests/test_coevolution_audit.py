"""Independent v0.7 mechanism audit; not empirical human-genetics validation."""
from copy import deepcopy
from dataclasses import fields, replace
from fractions import Fraction
from random import Random
import unittest

from institutional_lab.coevolution import ATTITUDES, LOCI, CoevolutionConfig, CoevolutionWorld, run
from institutional_lab.strategic import StrategicConfig, run as strategic_run


LEGACY_KEYS = (
    'initial_state_hash', 'initial_identity_hash', 'individuals', 'societies',
    'groups', 'ledger', 'trace', 'gene_events', 'identities', 'conflict_metrics',
    'group_conflict', 'group_trajectories', 'conflict_events', 'strategic_metrics',
    'strategic_events', 'treaties', 'credits', 'conflict_policy',
    'recent_public_contribution',
)


class ConstantRandom:
    """Only for a single controlled action; not a replacement simulation RNG."""
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


class CoevolutionAuditTests(unittest.TestCase):
    def assert_legacy_equal(self, first, second):
        for key in LEGACY_KEYS:
            self.assertEqual(first[key], second[key], key)

    def assert_conserved(self, world):
        world.check()
        report = world.report()
        ledger = report['ledger']
        self.assertEqual(ledger['initial'] + ledger['renewable_input'],
                         ledger['remaining'] + sum(ledger['outflows'].values()))
        self.assertEqual(ledger['balance'], 0)
        initial = sum(s['initial_population'] for s in world.societies)
        self.assertEqual(initial + sum(s['births'] - s['deaths'] for s in world.societies),
                         len(world.living()))
        for si, society in enumerate(world.societies):
            self.assertEqual(society['initial_population'] + society['births'] -
                society['deaths'] + society['migration_in'] - society['migration_out'],
                len(world.living(society=si)))
        self.assertEqual([sum(s['holdings'].values()) for s in world.societies],
                         world.initial_share_totals)
        metric = world.strategic_metrics
        self.assertEqual(metric['credit_food'], metric['credit_repaid'] +
                         metric['credit_defaulted'] +
                         sum(loan['outstanding'] for loan in world.credits))
        self.assertEqual(metric['treaty_escrow_posted'],
                         metric['treaty_escrow_returned'] +
                         metric['treaty_escrow_forfeited'] +
                         sum(sum(treaty['escrow'].values()) for treaty in world.treaties))
        for loan in world.credits:
            self.assertEqual(loan['principal'], loan['outstanding'] +
                             loan['repaid'] + loan['written_off'])

    def test_disabled_layer_preserves_v06_physical_social_financial_history(self):
        for environment in ('abundant', 'constrained', 'scarce'):
            config = CoevolutionConfig(coevolution_enabled=False, horizon=12,
                                       trace=True, environment=environment)
            base = StrategicConfig(**{field.name: getattr(config, field.name)
                                      for field in fields(StrategicConfig)})
            for seed in (0, 13, 71):
                with self.subTest(environment=environment, seed=seed):
                    self.assert_legacy_equal(strategic_run(seed, base), run(seed, config))

    def test_replay_is_exact_including_new_events_and_transmission(self):
        config = CoevolutionConfig(horizon=15, trace=True, trait_mutation=.2,
                                   signal_linkage='recombining')
        self.assertEqual(run(29, config), run(29, config))

    def test_founder_genomes_are_independent_of_identity_alignment_and_regime(self):
        a = CoevolutionWorld(47, CoevolutionConfig(identity_alignment='crosscut'))
        b = CoevolutionWorld(47, CoevolutionConfig(identity_alignment='aligned',
                             ancestry_bias=1., ideology_bias=0., organization_bias=0.),
                             regimes=('hereditary', 'neo_monarchy', 'resident_vote'))
        self.assertEqual(a.genomes, b.genomes)
        self.assertEqual(a.attitudes, b.attitudes)
        self.assertEqual({p.pid: p.gene for p in a.people.values()},
                         {p.pid: p.gene for p in b.people.values()})

    def test_unexpressed_genome_intervention_is_materially_neutral(self):
        config = CoevolutionConfig(trait_genetic_weight=0., signal_linkage='disabled',
                                   horizon=14, trace=True)
        a, b = CoevolutionWorld(23, config), CoevolutionWorld(23, config)
        for pid in sorted(b.genomes):
            for locus in LOCI:
                b.introduce_trait(pid, locus, 1 - b.genomes[pid][locus], label=f'audit_neutral_{pid}_{locus}')
        for _ in range(config.horizon):
            a.step()
            b.step()
            self.assert_legacy_equal(a.report(), b.report())
            self.assert_conserved(a)
            self.assert_conserved(b)

    def test_diagnostic_forecast_remains_pure_and_hidden_genotype_blind(self):
        world = CoevolutionWorld(18, CoevolutionConfig(signal_linkage='disabled'))
        party = world.living(group=0, adult=True)[:world.config.raid_party_size]
        before = deepcopy(world.report())
        rng_before = {name: rng.getstate() for name, rng in vars(world).items()
                      if isinstance(rng, Random)}
        first = world.forecast_raid(party, 2, observe=False)
        self.assertEqual(first, world.forecast_raid(party, 2, observe=False))
        self.assertEqual(before, world.report())
        self.assertEqual(rng_before, {name: rng.getstate()
                         for name, rng in vars(world).items() if isinstance(rng, Random)})
        for person in world.living(group=2):
            person.gene = 1 - person.gene
            for locus in world.genomes[person.pid]:
                world.genomes[person.pid][locus] = 1 - world.genomes[person.pid][locus]
        self.assertEqual(first, world.forecast_raid(party, 2, observe=False))
        # Deliberate private state injection above is a diagnostic, not a valid
        # ledger intervention, so no integrity check is claimed for that state.

    def test_resource_demography_credit_escrow_and_shares_conserve_every_tick(self):
        cases = [
            dict(environment='abundant', signal_linkage='tight', trait_mutation=.3),
            dict(environment='constrained', signal_linkage='recombining',
                 trait_mutation=1., attitude_learning=1., attitude_mutation=1.),
            dict(environment='scarce', casualty_probability=1.,
                 ideology_raid_values=(20.,) * 4, opportunity_cost_weight=0.,
                 treaty_mode='cheap_talk', institutional_authorization=False),
        ]
        for index, extra in enumerate(cases):
            config = CoevolutionConfig(horizon=25, trace=True, **extra)
            world = CoevolutionWorld(57 + index, config)
            for _ in range(config.horizon):
                world.step()
                self.assert_conserved(world)

    def action_worlds(self, locus, **extra):
        config = CoevolutionConfig(trait_genetic_weight=1., trait_cultural_weight=0.,
            trait_environment_weight=0., ideology_preferences_enabled=False,
            signal_linkage='disabled', **extra)
        low = CoevolutionWorld(11, config, trait_override={key: 0 for key in LOCI})
        high = deepcopy(low)
        donor, recipient = low.people[0], low.people[1]
        for world in (low, high):
            # Set a controlled outgroup comparison, without reclassifying genes.
            world.identities[0].ancestry = world.people[0].tag = 0
            world.identities[1].ancestry = world.people[1].tag = 1
            world.identities[0].ideology = world.identities[0].organization = 0
            world.identities[1].ideology = world.identities[1].organization = 1
            world.people[0].culture = 'C'
        high.introduce_trait(0, locus, 1, label='action_counterfactual')
        self.assertEqual(low.phenotype(0)[locus], 0.)
        self.assertEqual(high.phenotype(0)[locus], 1.)
        return low, high

    def test_ingroup_locus_changes_actual_outgroup_aid_not_food_or_combat_ability(self):
        low, high = self.action_worlds('ingroup_help', aid_probability=1.,
                                      verification_probability=0.)
        outcomes = []
        for world in (low, high):
            donor, recipient = world.people[0], world.people[1]
            world.societies[recipient.society]['bank'] += recipient.food
            recipient.food = 0
            self.assertEqual(world.affinity(0, 1), 0.)
            inventory = world.inventory()
            world.conflict_rng = ConstantRandom(.5)
            outcomes.append(world._aid(donor, recipient))
            self.assertEqual(world.inventory(), inventory)
            self.assertGreaterEqual(donor.food, 2)
            self.assert_conserved(world)
        # The implemented dimension favors insiders by withholding outsider aid;
        # it is not an unconditional increase in help or a competence advantage.
        self.assertEqual(outcomes, [True, False])
        self.assertEqual(low.conflict_metrics['aid_food'], 2)
        self.assertEqual(high.conflict_metrics['aid_food'], 0)

    def test_verification_locus_changes_actual_screening_and_paid_cost(self):
        low, high = self.action_worlds('verification', verification_probability=1.,
            verification_accuracy=1., verification_scope='all_recipients',
            verification_cost=1)
        outcomes = []
        for world in (low, high):
            world._recent_contribution[1] = False
            before = world.inventory()
            world.conflict_rng = ConstantRandom(.5)
            outcomes.append(world._verify(world.people[0], world.people[1]))
            paid = world.outflows['conflict_verification']
            self.assertEqual(world.inventory(), before - paid)
            self.assert_conserved(world)
        self.assertEqual(outcomes, [True, False])
        self.assertEqual(low.conflict_metrics['verification_checks'], 0)
        self.assertEqual(high.conflict_metrics['verification_checks'], 1)
        self.assertEqual(high.outflows['conflict_verification'], 1)

    def test_hostility_locus_can_trigger_actual_loss_making_theft_without_changing_odds(self):
        low, high = self.action_worlds('outgroup_hostility', theft_amount=2,
                                      theft_cost=1, theft_penalty=1)
        forecasts = [world.theft_expected_net(world.people[0], world.people[1])
                     for world in (low, high)]
        self.assertLess(forecasts[0][0], 0.)
        self.assertGreater(forecasts[1][0], 0.)
        self.assertEqual(forecasts[0][1:], forecasts[1][1:])
        outcomes = []
        for world in (low, high):
            before = world.inventory()
            world.conflict_rng = ConstantRandom(.1)
            outcomes.append(world._theft(world.people[0], world.people[1]))
            self.assertEqual(world.inventory(), before - world.outflows['conflict_theft'])
            self.assert_conserved(world)
        self.assertEqual(outcomes, [False, True])
        self.assertEqual(high.conflict_metrics['theft_attempts'], 1)

    def test_other_persons_hidden_genome_does_not_change_aid_theft_or_local_treaty_scores(self):
        world = CoevolutionWorld(12, CoevolutionConfig(signal_linkage='disabled'))
        donor, target = world.people[0], world.living(society=1, adult=True)[0]
        funding = world._funding_plan(0, 0)
        before = (world.aid_probability(donor, target),
                  world.theft_expected_net(donor, target),
                  {pid: score for pid, score in world._treaty_scores(0, 1, funding, 0).items()
                   if world.people[pid].society == 0})
        for person in world.living(society=1):
            for locus in ATTITUDES:
                world.introduce_trait(person.pid, locus, 1 - world.genomes[person.pid][locus],
                                      label=f'private_{person.pid}_{locus}')
        after = (world.aid_probability(donor, target),
                 world.theft_expected_net(donor, target),
                 {pid: score for pid, score in world._treaty_scores(0, 1, funding, 0).items()
                  if world.people[pid].society == 0})
        self.assertEqual(before, after)
        self.assert_conserved(world)

    def test_cultural_intervention_changes_expression_without_rewriting_genes(self):
        config = CoevolutionConfig(trait_genetic_weight=0., trait_cultural_weight=1.,
            trait_environment_weight=0., ideology_preferences_enabled=False)
        world = CoevolutionWorld(5, config)
        genomes = deepcopy(world.genomes)
        genes = {pid: person.gene for pid, person in world.people.items()}
        world.introduce_culture(0, attitudes=(1., 0., 1.), label='learned_profile')
        self.assertEqual(world.phenotype(0), dict(zip(ATTITUDES, (1., 0., 1.))))
        self.assertEqual(genomes, world.genomes)
        self.assertEqual(genes, {pid: person.gene for pid, person in world.people.items()})
        self.assertEqual(world.introductions[-1]['channel'], 'cultural')
        self.assert_conserved(world)

    def test_trait_inheritance_sources_mutations_and_deaths_reconstruct_all_counts(self):
        config = CoevolutionConfig(environment='abundant', horizon=15, initial_food=20,
            raids_enabled=False, interpersonal_enabled=False, trait_mutation=.35,
            attitude_learning=0., ideology_innovation=0., attitude_mutation=0.,
            signal_linkage='recombining')
        world = CoevolutionWorld(21, config)
        seen_births = set()
        for _ in range(config.horizon):
            world.step()
            for event in world.trait_events:
                if event['event'] != 'trait_birth' or event['pid'] in seen_births:
                    continue
                seen_births.add(event['pid'])
                for locus in LOCI:
                    source = event['sources'][locus]
                    self.assertIn(source, event['parents'])
                    self.assertEqual(event['inherited'][locus], world.genomes[source][locus])
                    self.assertEqual(event['genome'][locus], event['inherited'][locus] ^
                                     int(locus in event['mutations']))
                self.assertEqual(event['attitudes'], world.attitudes[event['cultural_parent']])
            for locus in LOCI:
                births = [e for e in world.trait_events if e['event'] == 'trait_birth']
                deaths = [e for e in world.trait_events if e['event'] == 'trait_death']
                ledger = world.trait_ledger[locus]
                for allele in (0, 1):
                    self.assertEqual(ledger[f'birth_inherited_{allele}'],
                        sum(e['inherited'][locus] == allele for e in births))
                    self.assertEqual(ledger[f'deaths_{allele}'],
                        sum(e['genome'][locus] == allele for e in deaths))
                self.assertEqual(len(deaths), len({e['pid'] for e in deaths}))
            self.assert_conserved(world)
        self.assertGreater(len(seen_births), 0)
        self.assertGreater(world.coevolution_metrics['trait_mutations'], 0)
        self.assertGreater(world.coevolution_metrics['trait_deaths'], 0)

    def test_cultural_learning_changes_attitudes_but_never_any_genetic_locus(self):
        config = CoevolutionConfig(attitude_learning=1., attitude_learning_rate=1.,
                                   ideology_innovation=0.)
        world = CoevolutionWorld(17, config)
        donor = world.people[0]
        # A uniquely better observable model, with all food transferred exactly.
        for person in world.living(society=0):
            if person.pid != 0:
                donor.food += person.food
                person.food = 0
        world.introduce_culture(0, attitudes=(1., 0., 1.), label='profile_model')
        genomes = deepcopy(world.genomes)
        legacy_genes = {pid: person.gene for pid, person in world.people.items()}
        world._learn_attitudes()
        self.assertGreater(world.coevolution_metrics['cultural_copies'], 0)
        self.assertEqual(world.attitudes[1], world.attitudes[0])
        self.assertEqual(genomes, world.genomes)
        self.assertEqual(legacy_genes, {pid: person.gene for pid, person in world.people.items()})
        self.assertTrue(any(event['event'] == 'attitude_copy' for event in world.trait_events))
        self.assert_conserved(world)

    def test_selection_terms_match_an_independent_exact_rational_reconstruction(self):
        config = CoevolutionConfig(environment='abundant', initial_food=20,
            trait_mutation=.2, exit_probability=.8, exit_cost=0,
            institutional_authorization=False, ideology_raid_values=(10.,) * 4,
            casualty_probability=.3, opportunity_cost_weight=0.)
        world = CoevolutionWorld(32, config)
        for _ in range(15):
            before = {p.pid: (p.group, dict(world.genomes[p.pid])) for p in world.living()}
            next_id = world.next_id
            world.step()
            n, m = len(before), len(world.living())
            rows = world.selection_decomposition[-len(LOCI):]
            if not n or not m:
                self.assertTrue(all(row['residual'] is None for row in rows))
                continue
            credits = {pid: 2 * int(world.people[pid].alive) for pid in before}
            for child in world.people.values():
                if child.pid >= next_id:
                    for parent in child.parents:
                        credits[parent] += 1
            self.assertEqual(sum(credits.values()), 2 * m)
            groups = {group for group, _ in before.values()}
            for row in rows:
                locus = row['locus']
                old = Fraction(sum(genome[locus] for _, genome in before.values()), n)
                new = Fraction(sum(world.genomes[p.pid][locus] for p in world.living()), m)
                transmitted = Fraction(sum(credits[pid] * genome[locus]
                    for pid, (_, genome) in before.items()), 2 * m)
                mean_w = Fraction(m, n)
                between = Fraction(0)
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
                self.assertAlmostEqual(row['after_mean'] - row['before_mean'],
                    row['within'] + row['between'] + row['transmission'], places=12)
            self.assert_conserved(world)

    def test_migration_only_changes_local_composition_not_world_selection(self):
        world = CoevolutionWorld(9)
        before = {p.pid: dict(group=p.group, genome=dict(world.genomes[p.pid]))
                  for p in world.living()}
        person = world.people[0]
        old_society = person.society
        person.group, person.society = 2, world.groups[2]['society']
        world.societies[old_society]['migration_out'] += 1
        world.societies[person.society]['migration_in'] += 1
        world._selection(before, world.next_id)
        for row in world.selection_decomposition:
            self.assertEqual(row['before_mean'], row['after_mean'])
            for term in ('selection', 'within', 'between', 'transmission', 'residual'):
                self.assertEqual(row[term], 0.)
        self.assert_conserved(world)

    def test_death_only_frequency_change_is_viability_not_birth_or_transmission(self):
        world = CoevolutionWorld(8, trait_override={'ingroup_help': 0})
        world.introduce_trait(0, 'ingroup_help', 1, label='doomed_carrier')
        before = {p.pid: dict(group=p.group, genome=dict(world.genomes[p.pid]))
                  for p in world.living()}
        world._kill(world.people[0], 'audit_viability')
        world._sync_traits()
        world._selection(before, world.next_id)
        row = next(row for row in world.selection_decomposition if row['locus'] == 'ingroup_help')
        self.assertLess(row['selection'], 0.)
        self.assertEqual(row['transmission'], 0.)
        self.assertAlmostEqual(row['selection'], row['after_mean'] - row['before_mean'])
        self.assertEqual(world.coevolution_metrics['trait_births'], 0)
        self.assertEqual(world.coevolution_metrics['trait_deaths'], 1)
        self.assert_conserved(world)

    def test_extinction_has_undefined_frequencies_not_zero_success(self):
        world = CoevolutionWorld(8)
        before = {p.pid: dict(group=p.group, genome=dict(world.genomes[p.pid]))
                  for p in world.living()}
        world.introduce_trait(0, 'ingroup_help', world.genomes[0]['ingroup_help'],
                              label='neutral_origin')
        for person in list(world.living()):
            world._kill(person, 'audit_extinction')
        world._sync_traits()
        world._selection(before, world.next_id)
        for row in world.selection_decomposition:
            self.assertIsNone(row['after_mean'])
            self.assertIsNone(row['selection'])
            self.assertIsNone(row['transmission'])
            self.assertEqual(row['undefined_reason'], 'extinction')
        outcome = world.report()['introduction_outcomes'][0]
        self.assertEqual(outcome['marker_mass'], 0)
        self.assertIsNone(outcome['marker_frequency'])
        self.assert_conserved(world)

    def test_neutral_origin_marker_does_not_change_actual_trajectory(self):
        config = CoevolutionConfig(horizon=15, trace=True)
        plain, marked = CoevolutionWorld(35, config), CoevolutionWorld(35, config)
        marked.introduce_trait(0, 'ingroup_help', marked.genomes[0]['ingroup_help'], label='neutral_origin')
        self.assertTrue(marked.introductions[0]['neutral'])
        for _ in range(config.horizon):
            plain.step()
            marked.step()
            self.assert_legacy_equal(plain.report(), marked.report())
            self.assertEqual(plain.genomes, marked.genomes)
            self.assertEqual(plain.attitudes, marked.attitudes)

    def test_linkage_controls_parental_association_not_real_ancestry_or_action_bonus(self):
        records = {}
        for mode in ('tight', 'recombining'):
            config = CoevolutionConfig(environment='abundant', initial_food=20,
                horizon=10, trait_mutation=0., raids_enabled=False,
                interpersonal_enabled=False, signal_linkage=mode, signal_recombination=.5)
            world = CoevolutionWorld(23, config)
            for _ in range(config.horizon):
                world.step()
                self.assert_conserved(world)
            births = [e for e in world.trait_events if e['event'] == 'trait_birth']
            self.assertTrue(births)
            records[mode] = births
        self.assertTrue(all(e['sources']['signal'] == e['sources']['signal_help']
                            for e in records['tight']))
        self.assertTrue(any(e['sources']['signal'] != e['sources']['signal_help']
                            for e in records['recombining']))

    def test_visible_signal_is_explicit_but_recipients_help_genotype_is_not_observed(self):
        config = CoevolutionConfig(trait_genetic_weight=1., trait_cultural_weight=0.,
            trait_environment_weight=0., signal_linkage='tight', signal_help_strength=1.)
        world = CoevolutionWorld(7, config, trait_override={'signal': 1, 'signal_help': 0})
        actor, target = world.people[0], world.people[1]
        old = world.aid_probability(actor, target)
        world.introduce_trait(1, 'signal_help', 1, label='target_hidden_receptor')
        self.assertEqual(world.aid_probability(actor, target), old)
        world.introduce_trait(0, 'signal_help', 1, label='actor_receptor')
        self.assertGreater(world.aid_probability(actor, target), old)
        self.assertEqual(world.aid_probability(actor, target), 1.)
        world.introduce_trait(1, 'signal', 0, label='visible_marker_removed')
        self.assertEqual(world.aid_probability(actor, target), old)
        self.assert_conserved(world)

    def test_raid_hostility_premium_requires_target_dissimilarity(self):
        low, high = self.action_worlds('outgroup_hostility')
        for world in (low, high):
            for target in world.living(group=2):
                target.tag = world.identities[target.pid].ancestry = 0
                world.identities[target.pid].ideology = 0
                world.identities[target.pid].organization = 0
        forecasts = [world.forecast_raid([world.people[0]], 2, observe=False)
                     for world in (low, high)]
        self.assertEqual(forecasts[0], forecasts[1])
        ingroup_scores = [world.raid_utilities([world.people[0]], forecast)[0]
                          for world, forecast in zip((low, high), forecasts)]
        self.assertEqual(ingroup_scores[0], ingroup_scores[1])
        # A mere propensity is not an across-the-board aggression bonus.
        self.assertEqual(low.preferences(0), high.preferences(0))
        for world in (low, high):
            for target in world.living(group=2):
                target.tag = world.identities[target.pid].ancestry = 1
                world.identities[target.pid].ideology = 1
                world.identities[target.pid].organization = 1
        outgroup_scores = [world.raid_utilities([world.people[0]], forecast)[0]
                           for world, forecast in zip((low, high), forecasts)]
        self.assertEqual(outgroup_scores[1] - outgroup_scores[0],
                         high.config.hostility_utility_scale)
        for world in (low, high):
            self.assert_conserved(world)

    def test_help_bias_is_not_silently_a_general_solidarity_bonus(self):
        low, high = self.action_worlds('ingroup_help')
        self.assertEqual(low.preferences(0), high.preferences(0))

    def test_invalid_falsy_trait_override_is_not_silently_accepted(self):
        for value in ([], (), '', False, 0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                CoevolutionWorld(0, trait_override=value)

    def test_single_introduction_is_globally_rare_but_one_sixth_local(self):
        world = CoevolutionWorld(4, trait_override={'ingroup_help': 0})
        world.introduce_trait(0, 'ingroup_help', 1, label='focal')
        outcome = world.report()['introduction_outcomes'][0]
        self.assertEqual(outcome['marker_mass'], 1)
        self.assertEqual(outcome['marker_frequency'], 1 / 36)
        self.assertEqual(outcome['focal_group_marker_frequency'], 1 / 6)
        self.assertEqual(outcome['focal_allele_count'], 1)

    def test_origin_marker_tracks_mutant_allele_only_without_recurrent_mutation(self):
        changed = False
        for mutation in (0., 1.):
            config = CoevolutionConfig(environment='abundant', initial_food=20,
                raids_enabled=False, interpersonal_enabled=False, trait_mutation=mutation)
            world = CoevolutionWorld(42, config, trait_override={'ingroup_help': 0})
            world.introduce_trait(0, 'ingroup_help', 1, label='focal')
            for _ in range(8):
                world.step()
                outcome = world.report()['introduction_outcomes'][0]
                if mutation == 0:
                    self.assertEqual(outcome['focal_allele_count'], outcome['marker_mass'])
                else:
                    changed |= outcome['focal_allele_count'] != outcome['marker_mass']
                self.assert_conserved(world)
        self.assertTrue(changed)

    def test_cultural_influence_mass_is_not_a_count_of_converts(self):
        config = CoevolutionConfig(attitude_learning=1., attitude_learning_rate=.25,
                                   ideology_innovation=0.)
        world = CoevolutionWorld(17, config)
        model = world.people[0]
        for person in world.living(society=0):
            if person.pid != 0:
                model.food += person.food
                person.food = 0
        world.introduce_culture(0, attitudes=(1., 0., 1.), label='focal')
        world._learn_attitudes()
        outcome = world.report()['introduction_outcomes'][0]
        self.assertGreater(outcome['marker_mass'], 1.)
        self.assertLess(outcome['marker_mass'], outcome['marked_individuals'])
        self.assertTrue(any(0 < mass < 1 for mass in world._cultural_markers['focal'].values()))
        self.assert_conserved(world)


if __name__ == '__main__':
    unittest.main()
