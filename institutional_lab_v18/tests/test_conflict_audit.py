"""Independent scientific/accounting audit of the v0.5 conflict extension.

These test invariants and controlled mechanisms, not empirical realism, an ESS,
or any expected ranking of the institutional labels.
"""
from dataclasses import fields, replace
import unittest

from institutional_lab.conflict import ConflictConfig, ConflictWorld, run
from institutional_lab.multilevel import StressConfig, run as stress_run


class ConflictAuditTests(unittest.TestCase):
    def test_disabled_extension_preserves_all_original_state(self):
        config = ConflictConfig(conflict_enabled=False, horizon=12, trace=True)
        base = StressConfig(**{field.name: getattr(config, field.name)
                             for field in fields(StressConfig)})
        for seed in (0, 7, 43):
            with self.subTest(seed=seed):
                old, new = stress_run(seed, base), run(seed, config)
                for key in ('initial_state_hash', 'individuals', 'societies',
                            'groups', 'ledger', 'trace', 'gene_events'):
                    self.assertEqual(old[key], new[key], key)
                self.assertFalse(any(new['conflict_metrics'].values()))

    def test_replay_includes_detailed_conflict_events(self):
        config = ConflictConfig(horizon=15, trace=True, raid_probability=.8,
                                theft_probability=.8)
        self.assertEqual(run(17, config), run(17, config))

    def test_anonymous_identity_renaming_changes_no_physical_behavior(self):
        config = ConflictConfig(horizon=10, trace=True,
                                ideology_learning=.3, organization_learning=.3)
        first, second = ConflictWorld(14, config), ConflictWorld(14, config)
        for person in second.people.values():
            person.tag = (person.tag + 1) % 4
        for identity in second.identities.values():
            identity.ancestry = (identity.ancestry + 1) % 4
            identity.ideology = (identity.ideology + 2) % 4
            identity.organization = (identity.organization + 3) % 4
        for _ in range(config.horizon):
            first.step()
            second.step()
        a, b = first.report(), second.report()
        for key in ('ledger', 'societies', 'groups', 'conflict_metrics',
                    'group_conflict', 'group_trajectories', 'gene_events'):
            self.assertEqual(a[key], b[key], key)
        self.assertEqual([{k: v for k, v in p.items() if k != 'tag'}
                          for p in a['individuals']],
                         [{k: v for k, v in p.items() if k != 'tag'}
                          for p in b['individuals']])

    def test_unexpressed_allele_has_no_hidden_conflict_effect(self):
        config = ConflictConfig(horizon=12, genetic_strength=0,
                                genetic_mutation=0, trace=True)
        a = run(11, config, initial_override={'gene': 0})
        b = run(11, config, initial_override={'gene': 1})
        for key in ('ledger', 'conflict_metrics', 'group_conflict',
                    'group_trajectories', 'identities'):
            self.assertEqual(a[key], b[key], key)
        self.assertEqual([{k: v for k, v in p.items() if k != 'gene'}
                          for p in a['individuals']],
                         [{k: v for k, v in p.items() if k != 'gene'}
                          for p in b['individuals']])

    def test_zero_identity_salience_removes_alignment_effect_on_conflict(self):
        config = ConflictConfig(horizon=10, ancestry_bias=0, ideology_bias=0,
                                organization_bias=0, trace=True)
        a = run(9, config)
        b = run(9, replace(config, identity_alignment='aligned'))
        # Different label copying counts are allowed, physical consequences are not.
        excluded = {'identity_changes', 'organization_changes'}
        self.assertEqual({k: v for k, v in a['conflict_metrics'].items() if k not in excluded},
                         {k: v for k, v in b['conflict_metrics'].items() if k not in excluded})
        for key in ('ledger', 'groups', 'societies', 'group_trajectories'):
            self.assertEqual(a[key], b[key], key)

    def test_failed_full_payment_is_atomic(self):
        world = ConflictWorld()
        participants = world.living(group=0, adult=True)
        before = (world.inventory(), [p.food for p in participants],
                  dict(world.outflows), list(world.conflict_events))
        amount = sum(p.food for p in participants) + 1
        self.assertFalse(world._pay(participants, amount, 'conflict_raid', 'audit'))
        self.assertEqual(before, (world.inventory(), [p.food for p in participants],
                                  dict(world.outflows), list(world.conflict_events)))
        world.check()

    def test_theft_moves_stock_and_charges_only_actual_cost(self):
        config = ConflictConfig(theft_amount=6, theft_cost=1, theft_penalty=1,
                                defense_investment=0)
        successes = failures = 0
        for seed in range(24):
            world = ConflictWorld(seed, config)
            actor, target = world.people[0], world.people[6]
            before = actor.food + target.food
            self.assertGreater(world.theft_expected_net(actor, target)[0], 0)
            self.assertTrue(world._theft(actor, target))
            event = world.conflict_events[-1]
            self.assertEqual(event['event'], 'theft')
            self.assertEqual(actor.food + target.food, before - config.theft_cost)
            self.assertEqual(world.outflows['conflict_theft'], config.theft_cost)
            successes += event['success']
            failures += not event['success']
            world.check()
        self.assertGreater(successes, 0)
        self.assertGreater(failures, 0)

    def test_noisy_verification_has_both_error_directions(self):
        config = ConflictConfig(verification_probability=1,
                                verification_accuracy=0, verification_cost=1)
        world = ConflictWorld(2, config)
        donor, recipient = world.people[0], world.people[1]
        world.identities[recipient.pid].badge = True
        world._recent_contribution[recipient.pid] = True
        self.assertFalse(world._verify(donor, recipient))
        world._recent_contribution[recipient.pid] = False
        self.assertTrue(world._verify(donor, recipient))
        self.assertEqual(world.conflict_metrics['verification_false_positives'], 1)
        self.assertEqual(world.conflict_metrics['verification_false_negatives'], 1)
        self.assertEqual(world.outflows['conflict_verification'], 2)
        world.check()

    def test_perfect_verification_does_not_read_alleles(self):
        world = ConflictWorld(1, ConflictConfig(verification_probability=1,
                                               verification_accuracy=1,
                                               verification_cost=0))
        donor, recipient = world.people[0], world.people[1]
        world.identities[recipient.pid].badge = True
        for gene in (0, 1):
            recipient.gene = gene
            world._recent_contribution[recipient.pid] = True
            self.assertTrue(world._verify(donor, recipient))
            world._recent_contribution[recipient.pid] = False
            self.assertFalse(world._verify(donor, recipient))

    def test_default_verification_skips_unbadged_recipients_without_cost(self):
        world = ConflictWorld(1, ConflictConfig(verification_probability=1,
                                               verification_accuracy=1,
                                               verification_cost=1))
        donor, recipient = world.people[0], world.people[1]
        self.assertFalse(world.identities[recipient.pid].badge)
        self.assertIsNone(world._recent_contribution[recipient.pid])
        before = donor.food
        self.assertTrue(world._verify(donor, recipient))
        self.assertEqual(donor.food, before)
        self.assertEqual(world.outflows['conflict_verification'], 0)
        self.assertEqual(world.conflict_metrics['verification_checks'], 0)
        world.check()

    def test_broad_screening_explicitly_rejects_unproven_recipients(self):
        world = ConflictWorld(1, ConflictConfig(verification_scope='all_recipients',
                                               verification_probability=1,
                                               verification_accuracy=1,
                                               verification_cost=1))
        donor, recipient = world.people[0], world.people[1]
        self.assertFalse(world.identities[recipient.pid].badge)
        self.assertIsNone(world._recent_contribution[recipient.pid])
        before = donor.food
        self.assertFalse(world._verify(donor, recipient))
        self.assertEqual(donor.food, before - 1)
        self.assertEqual(world.outflows['conflict_verification'], 1)
        self.assertEqual(world.conflict_metrics['verification_unknown_checks'], 1)
        self.assertEqual(world.conflict_metrics['verification_unknown_rejections'], 1)
        self.assertEqual(world.conflict_metrics['verification_false_negatives'], 0)
        self.assertEqual(world.conflict_metrics['verification_false_positives'], 0)
        world.check()

    def test_unknown_claim_acceptance_is_not_misreported_as_observed_defection(self):
        world = ConflictWorld(1, ConflictConfig(verification_probability=1,
                                               verification_accuracy=0,
                                               verification_cost=1))
        donor, recipient = world.people[0], world.people[1]
        world.identities[recipient.pid].badge = True
        self.assertIsNone(world._recent_contribution[recipient.pid])
        self.assertTrue(world._verify(donor, recipient))
        self.assertEqual(world.conflict_metrics['verification_unknown_accepts'], 1)
        self.assertEqual(world.conflict_metrics['verification_false_negatives'], 0)
        world.check()

    def test_founders_have_no_invented_badge_evidence(self):
        world = ConflictWorld(1, ConflictConfig(badge_spoof_probability=0,
                                               badge_cost=0))
        self.assertTrue(all(evidence is None for evidence in world._recent_contribution.values()))
        world._badges()
        self.assertFalse(any(identity.badge for identity in world.identities.values()))
        self.assertEqual(world.conflict_metrics['honest_badges'], 0)

    def test_last_tick_contribution_evidence_expires_without_work(self):
        config = ConflictConfig(interpersonal_enabled=False, raids_enabled=False,
                                defense_investment=0,
                                harvest_participation_by_society=(0., 0., 0.),
                                badge_spoof_probability=0, badge_cost=0)
        world = ConflictWorld(2, config)
        world._recent_contribution[0] = True
        world._badges()
        self.assertTrue(world.identities[0].badge)
        world.step()
        self.assertIsNone(world._recent_contribution[0])
        world._badges()
        self.assertFalse(world.identities[0].badge)

    def test_helping_culture_does_not_hardcode_theft_opportunity(self):
        config = ConflictConfig(aid_probability=0, theft_probability=1,
                                theft_amount=6, theft_cost=1, theft_penalty=1,
                                defense_investment=0)
        first = ConflictWorld(8, config, initial_override={'culture': 'C'})
        second = ConflictWorld(8, config, initial_override={'culture': 'D'})
        first._interpersonal()
        second._interpersonal()
        self.assertEqual(first.conflict_metrics, second.conflict_metrics)
        self.assertEqual(first.conflict_events, second.conflict_events)
        self.assertEqual([p.food for p in first.people.values()],
                         [p.food for p in second.people.values()])
        first.check()
        second.check()

    def test_casualty_estate_is_transfer_not_resource_destruction(self):
        world = ConflictWorld(6)
        person = world.people[0]
        inventory, estate = world.inventory(), person.food
        bank = world.societies[person.society]['bank']
        gene_deaths = world.gene_events['deaths_' + str(person.gene)]
        world._kill(person, 'audit')
        self.assertFalse(person.alive)
        self.assertEqual(person.food, 0)
        self.assertEqual(world.societies[person.society]['bank'], bank + estate)
        self.assertEqual(world.inventory(), inventory)
        self.assertEqual(world.gene_events['deaths_' + str(person.gene)], gene_deaths + 1)
        world._kill(person, 'duplicate_audit')
        self.assertEqual(world.conflict_metrics['combat_deaths'], 1)
        world.check()

    def test_target_depletion_reduces_loot_and_stops_materially_losing_raid(self):
        world = ConflictWorld(3)
        party = world.living(group=0, adult=True)[:world.config.raid_party_size]
        full_net, _, full_loot = world.raid_expected_net(party, 2)
        for person in world.living(group=2):
            world.societies[person.society]['bank'] += person.food
            person.food = 0
        empty_net, _, empty_loot = world.raid_expected_net(party, 2)
        self.assertGreater(full_loot, empty_loot)
        self.assertGreater(full_net, empty_net)
        self.assertLessEqual(empty_net, 0)
        world.check()

    def test_raid_margin_counts_casualties_in_both_battle_outcomes(self):
        config = ConflictConfig(raid_party_size=2, casualty_probability=.8,
                                casualty_aversion=3, defense_investment=0)
        world = ConflictWorld(3, config)
        party = world.living(group=0, adult=True)[:2]
        net, probability, loot = world.raid_expected_net(party, 2)
        # The target has more than two capable adults, but only two active
        # fighters enter the contest; paid guard strength is zero in this fixture.
        self.assertGreater(len(world.living(group=2, adult=True)), 2)
        self.assertEqual(probability, .5)
        expected_deaths = len(party) * (
            probability * .25 * config.casualty_probability
            + (1 - probability) * config.casualty_probability)
        expected_margin = probability * loot - config.raid_cost - config.casualty_aversion * expected_deaths
        self.assertAlmostEqual(net, expected_margin)

    def test_paid_defense_changes_returns_without_changing_identity(self):
        world = ConflictWorld(4, ConflictConfig(defense_investment=1))
        actor, target = world.people[0], world.people[6]
        before_net, before_probability, _ = world.theft_expected_net(actor, target)
        world._prepare_defense()
        after_net, after_probability, _ = world.theft_expected_net(actor, target)
        self.assertLess(after_probability, before_probability)
        self.assertLess(after_net, before_net)
        self.assertGreater(world.outflows['conflict_defense'], 0)
        world.check()

    def test_extreme_mortality_and_costs_preserve_ledger_and_demography(self):
        variants = (
            dict(casualty_probability=1, casualty_aversion=0, raid_cost=0,
                 raid_probability=1, defense_investment=0),
            dict(defense_investment=100, badge_cost=100,
                 verification_cost=100, raid_cost=100),
            dict(initial_food=0, theft_cost=0, raid_cost=0,
                 defense_investment=0, badge_cost=0),
        )
        for environment in ('abundant', 'constrained', 'scarce'):
            for variant in variants:
                with self.subTest(environment=environment, variant=variant):
                    result = run(12, ConflictConfig(environment=environment,
                                                  horizon=15, trace=True, **variant))
                    ledger = result['ledger']
                    self.assertEqual(ledger['initial'] + ledger['renewable_input'],
                                     ledger['remaining'] + sum(ledger['outflows'].values()))
                    societies = result['societies']
                    self.assertEqual(sum(s['initial_population'] + s['births'] - s['deaths']
                                         for s in societies), result['final_population'])
                    for person in result['individuals']:
                        self.assertGreaterEqual(person['food'], 0)
                        if not person['alive']:
                            self.assertEqual(person['food'], 0)


if __name__ == '__main__':
    unittest.main()
