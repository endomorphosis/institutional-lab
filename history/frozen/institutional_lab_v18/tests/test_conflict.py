import unittest
from dataclasses import fields, replace

from institutional_lab.multilevel import ECOLOGIES, REGIMES, StressConfig, run as stress_run
from institutional_lab.conflict import ConflictConfig, ConflictWorld, run


class ConflictTests(unittest.TestCase):
    def test_deterministic(self):
        config = ConflictConfig(horizon=8, trace=True, defection_temptation=5)
        self.assertEqual(run(13, config), run(13, config))

    def test_disabled_exact_v04(self):
        c = ConflictConfig(horizon=15, conflict_enabled=False, trace=True)
        base = StressConfig(**{f.name: getattr(c, f.name) for f in fields(StressConfig)})
        for seed in range(3):
            a, b = stress_run(seed, base), run(seed, c)
            for key in ('initial_state_hash', 'individuals', 'groups', 'societies',
                        'trace', 'gene_events', 'ledger', 'final_population'):
                self.assertEqual(a[key], b[key], key)
            self.assertEqual(b['conflict_events'], [])
            self.assertFalse(any(b['conflict_metrics'].values()))

    def test_resource_allele_and_demographic_ledgers(self):
        for environment in ECOLOGIES:
            for seed in range(5):
                world = ConflictWorld(seed, ConflictConfig(environment=environment,
                    defection_temptation=5, casualty_probability=.6, genetic_mutation=.4,
                    horizon=25, raid_probability=.9))
                for _ in range(world.config.horizon):
                    world.step()
                    world.check()
                report = world.report()
                self.assertEqual(report['ledger']['balance'], 0)
                self.assertEqual(report['final_population'],
                    sum(s['initial_population'] + s['births'] - s['deaths'] for s in report['societies']))

    def test_initial_physical_state_independent_of_alignment_and_regime(self):
        hashes, marginals = set(), []
        for alignment in ('crosscut', 'aligned'):
            for rotation in range(3):
                world = ConflictWorld(17, ConflictConfig(identity_alignment=alignment),
                                      REGIMES[rotation:] + REGIMES[:rotation])
                hashes.add(world.initial_state_hash)
                marginals.append(world.initial_identity_counts)
        self.assertEqual(len(hashes), 1)
        self.assertTrue(all(x == marginals[0] for x in marginals))

    def test_social_dimensions_are_distinct_and_crosscut(self):
        world = ConflictWorld(2)
        self.assertTrue(any(x.ancestry != x.ideology for x in world.identities.values()))
        self.assertTrue(any(x.ideology != x.organization for x in world.identities.values()))
        aligned = ConflictWorld(2, ConflictConfig(identity_alignment='aligned'))
        self.assertTrue(all(x.ancestry == x.ideology == x.organization for x in aligned.identities.values()))

    def test_identity_neutralization_preserves_material_trajectory(self):
        c = ConflictConfig(horizon=12, defection_temptation=5, ancestry_bias=0,
                           ideology_bias=0, organization_bias=0, trace=True)
        left, right = run(5, c), run(5, replace(c, identity_alignment='aligned'))
        for key in ('individuals', 'groups', 'societies', 'ledger', 'trace'):
            self.assertEqual(left[key], right[key], key)

    def test_paid_defense_reduces_success_probability(self):
        world = ConflictWorld(config=ConflictConfig(defense_investment=2))
        before = world.theft_expected_net(world.people[0], world.people[1])[1]
        world._prepare_defense()
        after = world.theft_expected_net(world.people[0], world.people[1])[1]
        self.assertLess(after, before)
        self.assertEqual(world.outflows['conflict_defense'], 72)
        self.assertEqual(sum(world._group_defense.values()), 72)
        world.check()

    def test_defense_and_attack_cannot_overdraw_food(self):
        c = ConflictConfig(initial_food=0, raid_probability=1, theft_probability=1,
                           badge_spoof_probability=1, defense_investment=99)
        world = ConflictWorld(config=c)
        world._prepare_defense()
        world._interpersonal()
        world._raids()
        self.assertEqual(sum(world.outflows.values()), 0)
        self.assertFalse(any(world._group_defense.values()))
        self.assertTrue(all(p.food == 0 for p in world.people.values()))
        world.check()

    def test_paid_theft_is_transfer_plus_cost(self):
        c = ConflictConfig(initial_food=10, theft_cost=1, theft_amount=10, theft_penalty=0)
        world = ConflictWorld(2, c)
        before = world.inventory()
        self.assertTrue(world._theft(world.people[0], world.people[1]))
        self.assertEqual(world.inventory(), before - 1)
        self.assertEqual(world.outflows['conflict_theft'], 1)
        world.check()

    def test_defense_prevents_profitable_raid_and_prevents_fee(self):
        c = ConflictConfig(raid_probability=1, initial_food=10, defense_investment=7,
                           defense_effectiveness=100, raid_cost=2)
        world = ConflictWorld(1, c)
        world._prepare_defense()
        world._raids()
        self.assertEqual(world.conflict_metrics['raids'], 0)
        self.assertGreater(world.conflict_metrics['raid_peace_choices'], 0)
        self.assertEqual(world.outflows['conflict_raid'], 0)
        world.check()

    def test_combat_death_uses_same_estate_and_allele_ledger(self):
        world = ConflictWorld(4)
        victim = world.people[0]
        gene, food, inventory = victim.gene, victim.food, world.inventory()
        bank = world.societies[victim.society]['bank']
        world._kill(victim, 'test_combat')
        self.assertFalse(victim.alive)
        self.assertEqual(victim.food, 0)
        self.assertEqual(world.inventory(), inventory)
        self.assertEqual(world.societies[victim.society]['bank'], bank + food)
        self.assertEqual(world.gene_events['deaths_' + str(gene)], 1)
        world._kill(victim, 'duplicate')
        self.assertEqual(world.conflict_metrics['combat_deaths'], 1)
        world._transfer_estates()
        world.check()

    def test_raiders_and_active_defenders_displace_work(self):
        world = ConflictWorld(5, ConflictConfig(casualty_probability=0, defense_investment=0))
        party = world.living(group=0, adult=True)[:3]
        net, probability, _ = world.raid_expected_net(party, 2)
        self.assertTrue(world._raid(0, 2, party, net, probability))
        self.assertEqual(len(world._displaced), 6)
        self.assertTrue(all(not world._can_work(p) for p in party))
        world.check()

    def test_casualty_risk_matches_resolution_probability(self):
        c = ConflictConfig(casualty_probability=.8, casualty_aversion=3,
                           defense_investment=0, raid_cost=2)
        world = ConflictWorld(config=c)
        party = world.living(group=0, adult=True)[:3]
        net, p, loot = world.raid_expected_net(party, 2)
        expected_deaths = .8 * ((1 - p) + .25 * p) * len(party)
        self.assertAlmostEqual(net, p * loot - 2 - expected_deaths * 3)

    def test_nonworkers_contribution_evidence_expires(self):
        c = ConflictConfig(interpersonal_enabled=False, raids_enabled=False,
                           defense_investment=0, harvest_participation_by_society=(0., 0., 0.))
        world = ConflictWorld(config=c)
        world._recent_contribution = dict.fromkeys(world.people, True)
        world.step()
        self.assertTrue(all(value is None for value in world._recent_contribution.values()))

    def test_badges_are_not_inherited_genes_or_infallible(self):
        c = ConflictConfig(badge_spoof_probability=1, badge_cost=1,
                           verification_probability=1, verification_accuracy=1)
        world = ConflictWorld(config=c, initial_override={'gene': 0})
        world._recent_contribution = dict.fromkeys(world.people, False)
        world._badges()
        self.assertTrue(all(x.badge and x.spoofed for x in world.identities.values()))
        self.assertFalse(world._verify(world.people[0], world.people[1]))
        self.assertGreater(world.outflows['conflict_verification'], 0)
        world.check()

    def test_noisy_verification_can_reject_honest_and_accept_spoofer(self):
        c = ConflictConfig(verification_probability=1, verification_accuracy=0)
        world = ConflictWorld(config=c)
        world.identities[1].badge = True
        world.identities[2].badge = True
        world._recent_contribution[1] = True
        self.assertFalse(world._verify(world.people[0], world.people[1]))
        world._recent_contribution[2] = False
        self.assertTrue(world._verify(world.people[0], world.people[2]))
        self.assertEqual(world.conflict_metrics['verification_false_positives'], 1)
        self.assertEqual(world.conflict_metrics['verification_false_negatives'], 1)
        world.check()

    def test_mechanisms_activate_in_productive_control(self):
        r = run(0, ConflictConfig(environment='abundant', horizon=20, defection_temptation=5, trace=True))
        for metric in ('aid_food', 'stolen_food', 'raids', 'raid_loot', 'combat_deaths',
                       'verification_checks', 'spoofed_badges', 'spoof_aid_food',
                       'conflict_work_displacement'):
            self.assertGreater(r['conflict_metrics'][metric], 0, metric)
        self.assertEqual(len(r['group_trajectories']), 20 * 6)
        self.assertEqual(sum(x['raid_loot_in'] for x in r['group_conflict']), r['conflict_metrics']['raid_loot'])
        self.assertEqual(sum(x['raid_loot_out'] for x in r['group_conflict']), r['conflict_metrics']['raid_loot'])
        costs = [x for x in r['conflict_events'] if x['event'] == 'cost']
        for bucket in ('conflict_defense', 'conflict_theft', 'conflict_raid', 'conflict_badges', 'conflict_verification'):
            self.assertEqual(sum(x['food'] for x in costs if x['bucket'] == bucket), r['ledger']['outflows'][bucket])
        for event in costs:
            self.assertEqual(sum(p['food'] for p in event['payers']), event['food'])

    def test_invalid_config(self):
        for kwargs in ({'raid_probability': 2}, {'raid_cost': -1}, {'badge_cost': .5},
                       {'verification_accuracy': float('nan')}, {'identity_alignment': 'race'},
                       {'harvest_participation_by_society': (1, 1)}, {'defense_effectiveness': -1},
                       {'raids_enabled': 1}, {'raid_party_size': 0}, {'ancestry_bias': True},
                       {'verification_scope': 'unknown'}):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                ConflictConfig(**kwargs)


if __name__ == '__main__':
    unittest.main()
