"""Mechanism/unit tests. These prove implementation contracts, not human realism."""
from dataclasses import fields, replace
import unittest

from institutional_lab.conflict import ConflictConfig, run as conflict_run
from institutional_lab.multilevel import REGIMES
from institutional_lab.strategic import StrategicConfig, StrategicWorld, run


class StrategicTests(unittest.TestCase):
    def world(self, **kwargs):
        return StrategicWorld(7, StrategicConfig(**kwargs))

    def test_validation(self):
        for options in ({'strategic_enabled': 1}, {'institutional_authorization': 0},
                        {'treaty_mode': 'enforced_peace'}, {'treaty_duration': 0},
                        {'treaty_bond': -1}, {'credit_duration': True},
                        {'opportunity_cost_weight': float('nan')},
                        {'intelligence_noise': 2}, {'policy_cultural_learning': -1},
                        {'ideology_raid_values': (1, 2)},
                        {'ideology_solidarity': (0, -1, 0, 0)}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                StrategicConfig(**options)

    def test_same_initial_physical_and_identity_states(self):
        a = self.world()
        b = self.world(treaty_mode='none', policy_learning=False,
                       opportunity_cost_weight=0, ideology_preferences_enabled=False)
        self.assertEqual(a.initial_state_hash, b.initial_state_hash)
        self.assertEqual(a.initial_identity_hash, b.initial_identity_hash)
        self.assertEqual(a.initial_genes, b.initial_genes)

    def test_disabled_exact_v05_including_random_state(self):
        config = StrategicConfig(strategic_enabled=False, horizon=12, trace=True)
        old_config = ConflictConfig(**{f.name: getattr(config, f.name) for f in fields(ConflictConfig)})
        old, new = conflict_run(2, old_config), run(2, config)
        for key in ('individuals', 'societies', 'groups', 'ledger', 'trace', 'gene_events',
                    'initial_state_hash', 'initial_identity_hash', 'conflict_events',
                    'conflict_metrics', 'group_trajectories', 'identities'):
            self.assertEqual(old[key], new[key], key)
        self.assertFalse(any(new['strategic_metrics'].values()))

    def test_resident_owner_and_ruler_are_actual_franchises(self):
        worlds = [StrategicWorld(7, StrategicConfig(), regimes=(regime,) * 3) for regime in REGIMES]
        scores = {p.pid: 1. for p in worlds[0].living(society=0, adult=True)}
        for world in worlds:
            # One owner controls all shares; most residents and ruler disagree.
            society = world.societies[0]
            controller = society['controller']
            owner = next(p.pid for p in world.living(society=0, adult=True) if p.pid != controller)
            total = sum(society['holdings'].values())
            society['holdings'] = dict.fromkeys(society['holdings'], 0)
            society['holdings'][owner] = total
            votes = {pid: -1. for pid in scores}
            votes[owner] = 1.
            approved = world.decision(0, 'test', votes)
            self.assertEqual(approved, society['regime'] == 'neo_monarchy')
            world.check()
        self.assertEqual(len(worlds[0].strategic_events[-1]['ballots']), 1)
        self.assertEqual(len(worlds[1].strategic_events[-1]['ballots']), 12)
        self.assertEqual(len(worlds[2].strategic_events[-1]['ballots']), 1)

    def test_tie_is_not_authorization(self):
        world = StrategicWorld(7, StrategicConfig(), regimes=('resident_vote',) * 3)
        adults = world.living(society=0, adult=True)
        scores = {p.pid: 1 if i < len(adults) // 2 else -1 for i, p in enumerate(adults)}
        self.assertFalse(world.decision(0, 'tie', scores))

    def test_public_funding_is_conserved_and_taxes_dissenters(self):
        world = self.world()
        resident = world.living(society=0)[0]
        resident.food -= 3
        world.societies[0]['bank'] += 3
        plan = world._funding_plan(0, 8)
        self.assertEqual(plan['bank'], 3)
        self.assertEqual(sum(plan['private'].values()), 5)
        inventory = world.inventory()
        world._execute_funding(plan, 'conflict_defense')
        self.assertEqual(world.inventory(), inventory - 8)
        self.assertEqual(world.outflows['conflict_defense'], 8)
        self.assertTrue(all(p.food >= 2 for p in world.living(society=0)))
        world.check()

    def test_unaffordable_plan_is_atomic(self):
        world = self.world(initial_food=2)
        before = world.inventory()
        self.assertIsNone(world._funding_plan(0, 1))
        self.assertEqual(world.inventory(), before)
        world.check()

    def test_funded_defense_is_effective_without_regime_bonus(self):
        world = self.world(institutional_authorization=False, treaty_mode='none', credit_enabled=False)
        party = world.living(group=0, adult=True)[:3]
        before = world.forecast_raid(party, 2)['actual_probability']
        inventory = world.inventory()
        world._prepare_defense()
        after = world.forecast_raid(party, 2)['actual_probability']
        self.assertLess(after, before)
        self.assertEqual(world.inventory(), inventory - world.outflows['conflict_defense'])
        self.assertEqual(sum(world._group_defense.values()), world.outflows['conflict_defense'])
        world.check()

    def test_zero_defense_is_really_demilitarized(self):
        result = run(3, StrategicConfig(horizon=8, defense_investment=0))
        self.assertEqual(result['conflict_metrics']['defense_spending'], 0)
        self.assertEqual(result['strategic_metrics']['defense_proposals'], 0)

    def test_raid_opportunity_rate_does_not_preset_strategic_aggression(self):
        c = StrategicConfig(horizon=12, trace=True)
        a, b = run(5, replace(c, raid_probability=0)), run(5, replace(c, raid_probability=1))
        for key in ('individuals', 'ledger', 'strategic_events', 'conflict_events', 'strategic_metrics'):
            self.assertEqual(a[key], b[key], key)

    def test_work_forecast_prices_scarcity_and_not_hidden_gene(self):
        world = self.world()
        person = world.people[0]
        initial = world.expected_work(person)
        person.gene = 1 - person.gene
        self.assertEqual(world.expected_work(person), initial)
        group = world.groups[person.group]
        group['biomass'], group['growth'] = 0, 0
        self.assertEqual(world.expected_work(person), 0)

    def test_cooperator_opportunity_cost_is_shared_not_private_wage(self):
        world = self.world(genetic_strength=0, ideology_preferences_enabled=False,
                          uncertainty_aversion=0, casualty_probability=0,
                          treaty_mode='none', raid_cost=0)
        for p in world.people.values():
            p.culture = 'C'
        party = world.living(group=0, adult=True)[:3]
        forecast = world.forecast_raid(party, 2)
        utilities = world.raid_utilities(party, forecast)
        resident_count = len(world.living(society=0))
        self.assertEqual(forecast['work_cost'], 9)
        self.assertEqual(forecast['public_work_cost'], 9)
        self.assertTrue(all(value == 0 for value in forecast['private_work_costs'].values()))
        own_loot = forecast['estimated_probability'] * forecast['loot'] / len(party)
        self.assertAlmostEqual(utilities[party[0].pid], own_loot - 9 / resident_count)
        nonfighter = next(p for p in world.living(society=0, adult=True) if p not in party)
        self.assertAlmostEqual(utilities[nonfighter.pid], -9 / resident_count)
        outsider = world.living(society=1, adult=True)[0]
        self.assertEqual(utilities[outsider.pid], 0)

    def test_private_defector_output_is_personal_opportunity(self):
        world = self.world(genetic_strength=0, ideology_preferences_enabled=False,
                          uncertainty_aversion=0, casualty_probability=0,
                          treaty_mode='none', raid_cost=0)
        for p in world.people.values():
            p.culture = 'D'
        party = world.living(group=0, adult=True)[:3]
        forecast = world.forecast_raid(party, 2)
        self.assertEqual(forecast['public_work_cost'], 0)
        self.assertEqual(forecast['work_cost'], sum(forecast['private_work_costs'].values()))
        own_loot = forecast['estimated_probability'] * forecast['loot'] / len(party)
        self.assertEqual(world.raid_utilities(party, forecast)[party[0].pid], own_loot - world.expected_work(party[0]))

    def test_single_tick_guards_do_not_get_multitick_service_bonus(self):
        worlds = [self.world(security_horizon=h, treaty_mode='none', credit_enabled=False) for h in (1, 9)]
        for world in worlds:
            world._prepare_defense()
        self.assertEqual(worlds[0].strategic_events, worlds[1].strategic_events)
        self.assertEqual(worlds[0]._group_defense, worlds[1]._group_defense)

    def test_ideology_preferences_are_separate_from_affinity(self):
        world = self.world(ancestry_bias=0, ideology_bias=0, organization_bias=0)
        world.identities[0].ideology, world.identities[1].ideology = 1, 3
        self.assertEqual(world.affinity(0, 1), .5)
        self.assertNotEqual(world.preferences(0), world.preferences(1))
        neutral = self.world(ideology_preferences_enabled=False)
        self.assertEqual(neutral.preferences(0), dict(raid=0., solidarity=0., promise=0.))

    def test_bilateral_pact_expiry_returns_exact_deposits_once(self):
        world = self.world(institutional_authorization=False, treaty_duration=2)
        before = world.inventory()
        world._phase_tick = 1
        world._negotiate_treaties()
        self.assertEqual(len(world.treaties), 3)
        self.assertEqual(world.inventory(), before - 6 * world.config.treaty_negotiation_cost)
        self.assertEqual(sum(sum(t['escrow'].values()) for t in world.treaties), 24)
        world._phase_tick = 2
        world._settle_treaties()
        self.assertEqual(world.strategic_metrics['treaty_expirations'], 0)
        world._phase_tick = 3
        world._settle_treaties()
        world._settle_treaties()
        self.assertEqual(world.strategic_metrics['treaty_expirations'], 3)
        self.assertEqual(world.strategic_metrics['treaty_escrow_returned'], 24)
        world.check()

    def test_either_constituency_can_refuse_treaty(self):
        world = StrategicWorld(3, StrategicConfig(ideology_raid_values=(10.,) * 4,
            ideology_solidarity=(0.,) * 4), regimes=('resident_vote',) * 3)
        before = world.inventory()
        world._negotiate_treaties()
        self.assertFalse(world.treaties)
        self.assertEqual(world.inventory(), before)

    def test_breach_is_possible_and_compensates_victim_not_food_sink(self):
        world = self.world(institutional_authorization=False, casualty_probability=0,
                          opportunity_cost_weight=0, treaty_negotiation_cost=0)
        world._phase_tick = 1
        world._negotiate_treaties()
        treaty = world.active_treaty(0, 1)
        self.assertIsNotNone(treaty)
        inventory, victim_bank = world.inventory(), world.societies[1]['bank']
        world._breach_treaty(treaty['id'], 0)
        self.assertEqual(world.inventory(), inventory)
        self.assertEqual(world.societies[1]['bank'], victim_bank + 2 * world.config.treaty_bond)
        self.assertIsNone(world.active_treaty(0, 1))
        with self.assertRaises(ValueError):
            world._breach_treaty(treaty['id'], 0)
        world.check()

    def test_cheap_talk_has_no_hidden_bond_or_forced_peace(self):
        world = self.world(institutional_authorization=False, treaty_mode='cheap_talk')
        world._negotiate_treaties()
        party = world.living(group=0, adult=True)[:3]
        self.assertIsNotNone(world.active_treaty(0, 1))
        self.assertEqual(world.forecast_raid(party, 2)['breach_cost'], 0)
        self.assertEqual(world.strategic_metrics['treaty_escrow_posted'], 0)
        world.check()

    def test_authorization_does_not_override_soldier_refusal(self):
        world = self.world(institutional_authorization=False, treaty_mode='none',
                          opportunity_cost_weight=100, ideology_raid_values=(0.,) * 4,
                          ideology_solidarity=(0.,) * 4)
        world._raids()
        self.assertEqual(world.conflict_metrics['raids'], 0)
        self.assertGreater(world.strategic_metrics['volunteer_rejections'], 0)
        self.assertTrue(all(x['authorized'] for x in world.strategic_events if x['event'] == 'decision'))

    def test_experience_updates_without_changing_genes_or_production(self):
        world = self.world(treaty_mode='none', casualty_probability=0)
        party = world.living(group=0, adult=True)[:3]
        genes = {pid: p.gene for pid, p in world.people.items()}
        forecast = world.forecast_raid(party, 2)
        world._execute_strategic_raid(0, 2, party, forecast)
        self.assertEqual(world.conflict_policy[0]['observations'], 1)
        self.assertEqual(world.strategic_metrics['policy_updates'], 1)
        self.assertEqual(genes, {pid: p.gene for pid, p in world.people.items()})
        self.assertEqual(world.strategic_metrics['treaty_breaches'], 0)
        world.check()

    def test_credit_is_transfer_and_claim_not_food_creation(self):
        world = self.world(ideology_solidarity=(1.,) * 4)
        borrower = world.people[0]
        world.societies[0]['bank'] += borrower.food
        borrower.food = 0
        inventory = world.inventory()
        world._credit_phase()
        self.assertEqual(world.inventory(), inventory)
        self.assertEqual(borrower.food, 2)
        self.assertEqual(world.strategic_metrics['credit_food'], 2)
        loan = world.credits[0]
        world.societies[0]['bank'] -= 2
        borrower.food += 2
        world._phase_tick = 1
        world._credit_phase()
        self.assertEqual(loan['status'], 'repaid')
        self.assertEqual(loan['repaid'], 2)
        self.assertEqual(world.inventory(), inventory)
        world._credit_phase()
        self.assertEqual(world.strategic_metrics['credit_repaid'], 2)
        world.check()

    def test_credit_default_does_not_destroy_food_twice(self):
        world = self.world(ideology_solidarity=(1.,) * 4)
        borrower = world.people[0]
        world.societies[0]['bank'] += borrower.food
        borrower.food = 0
        world._credit_phase()
        inventory = world.inventory()
        world._phase_tick = world.config.credit_duration
        world._credit_phase()
        self.assertEqual(world.credits[0]['status'], 'defaulted')
        self.assertEqual(world.strategic_metrics['credit_defaulted'], 2)
        self.assertEqual(world.inventory(), inventory)
        world.check()

    def test_ablation_layers_are_inactive(self):
        result = run(2, StrategicConfig(horizon=20, policy_learning=False,
                    credit_enabled=False, treaty_mode='none', raids_enabled=False))
        for name in ('policy_updates', 'policy_copies', 'credit_issued', 'credit_food',
                     'credit_repaid', 'credit_defaulted', 'treaty_proposals', 'treaties_signed'):
            self.assertEqual(result['strategic_metrics'][name], 0, name)
        self.assertEqual(result['conflict_metrics']['raids'], 0)

    def test_all_ecologies_ledger_alleles_and_demography(self):
        for ecology in ('abundant', 'constrained', 'scarce'):
            for seed in range(8):
                world = StrategicWorld(seed, StrategicConfig(environment=ecology,
                    horizon=25, defection_temptation=5, casualty_probability=.7,
                    genetic_mutation=.4, opportunity_cost_weight=.3))
                for _ in range(world.config.horizon):
                    world.step()
                self.assertEqual(world.report()['ledger']['balance'], 0)
                world.check()


if __name__ == '__main__':
    unittest.main()
