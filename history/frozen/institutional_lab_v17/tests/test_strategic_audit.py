"""Independent v0.6 mechanism audit, not empirical validation of human society."""
from copy import deepcopy
from dataclasses import fields, replace
from random import Random
import unittest

from institutional_lab.conflict import ConflictConfig, run as conflict_run
from institutional_lab.strategic import StrategicConfig, StrategicWorld, run


class StrategicAuditTests(unittest.TestCase):
    def test_disabled_layer_preserves_v05_physical_and_social_history(self):
        keys = ('initial_state_hash', 'initial_identity_hash', 'individuals',
                'societies', 'groups', 'ledger', 'trace', 'gene_events',
                'identities', 'conflict_metrics', 'group_conflict',
                'group_trajectories', 'conflict_events')
        for disabled in ({'strategic_enabled': False}, {'conflict_enabled': False}):
            config = StrategicConfig(horizon=12, trace=True, **disabled)
            base = ConflictConfig(**{field.name: getattr(config, field.name)
                                     for field in fields(ConflictConfig)})
            for seed in (0, 13, 71):
                with self.subTest(disabled=disabled, seed=seed):
                    old, new = conflict_run(seed, base), run(seed, config)
                    for key in keys:
                        self.assertEqual(old[key], new[key], key)
                    self.assertFalse(any(new['strategic_metrics'].values()))

    def test_replay_includes_strategic_events_and_accounts(self):
        config = StrategicConfig(horizon=15, trace=True, raid_probability=.8,
                                 theft_probability=.8)
        self.assertEqual(run(19, config), run(19, config))

    def test_diagnostic_forecast_is_pure_and_cannot_peek_at_future_outcome(self):
        world = StrategicWorld(27)
        party = world.living(group=0, adult=True)[:world.config.raid_party_size]
        before = {name: rng.getstate() for name, rng in vars(world).items()
                  if isinstance(rng, Random)}
        ledger = (world.inventory(), dict(world.outflows))
        report = deepcopy(world.report())
        first = world.forecast_raid(party, 2, observe=False)
        second = world.forecast_raid(party, 2, observe=False)
        self.assertEqual(first, second)
        self.assertEqual(before, {name: rng.getstate()
                                 for name, rng in vars(world).items()
                                 if isinstance(rng, Random)})
        self.assertEqual(ledger, (world.inventory(), dict(world.outflows)))
        self.assertEqual(report, world.report())

    def test_information_error_does_not_change_physical_contest(self):
        accurate = StrategicWorld(8, StrategicConfig(intelligence_noise=0.))
        noisy = StrategicWorld(8, StrategicConfig(intelligence_noise=1.))
        actuals = []
        for world in (accurate, noisy):
            party = world.living(group=0, adult=True)[:world.config.raid_party_size]
            before = world.conflict_rng.getstate()
            forecasts = [world.forecast_raid(party, 2, observe=True) for _ in range(10)]
            self.assertEqual(before, world.conflict_rng.getstate())
            self.assertEqual(len({row['actual_probability'] for row in forecasts}), 1)
            actuals.append(forecasts[0]['actual_probability'])
            world.check()
        self.assertEqual(actuals[0], actuals[1])

    def test_opportunity_cost_changes_choice_margin_not_success_probability(self):
        worlds = [StrategicWorld(2, StrategicConfig(opportunity_cost_weight=weight))
                  for weight in (0., 1., 2.)]
        forecasts = [world.forecast_raid(
            world.living(group=0, adult=True)[:world.config.raid_party_size],
            2, observe=False) for world in worlds]
        self.assertGreater(forecasts[1]['work_cost'], 0)
        self.assertGreater(forecasts[0]['expected_material_net'],
                           forecasts[1]['expected_material_net'])
        self.assertGreater(forecasts[1]['expected_material_net'],
                           forecasts[2]['expected_material_net'])
        self.assertEqual(len({row['actual_probability'] for row in forecasts}), 1)

    def test_perfect_and_noisy_assessments_consume_same_information_draws(self):
        worlds = [StrategicWorld(8, StrategicConfig(intelligence_noise=noise))
                  for noise in (0., 1.)]
        for world in worlds:
            party = world.living(group=0, adult=True)[:world.config.raid_party_size]
            for _ in range(10):
                world.forecast_raid(party, 2, observe=True)
        self.assertEqual(worlds[0].strategic_rng.getstate(),
                         worlds[1].strategic_rng.getstate())

    def test_franchise_is_not_unanimous_resident_consent(self):
        config = StrategicConfig()
        worlds = {regime: StrategicWorld(6, config, regimes=(regime,) * 3)
                  for regime in ('resident_vote', 'neo_monarchy', 'hereditary')}
        for regime, world in worlds.items():
            owners = {pid for pid, shares in world.societies[0]['holdings'].items()
                      if shares > 0}
            scores = {person.pid: -1. if person.pid in owners else 1.
                      for person in world.living(adult=True)}
            approved = world.decision(0, 'audit', scores)
            self.assertEqual(approved, regime != 'neo_monarchy')
            event = world.strategic_events[-1]
            self.assertEqual(event['event'], 'decision')
            self.assertEqual(event['authorized'], approved)
            if regime == 'neo_monarchy':
                self.assertEqual({vote['pid'] for vote in event['ballots']}, owners)
            if regime == 'hereditary':
                self.assertEqual(len(event['ballots']), 1)
            world.check()

    def test_exact_half_weight_is_not_authorization(self):
        world = StrategicWorld(3, regimes=('resident_vote',) * 3)
        residents = world.living(society=0, adult=True)
        scores = {p.pid: 1. if index < len(residents) // 2 else -1.
                  for index, p in enumerate(residents)}
        self.assertFalse(world.decision(0, 'audit_tie', scores))
        self.assertFalse(world.decision(0, 'audit_indifference', dict.fromkeys(scores, 0.)))

    def test_owner_franchise_retains_nonresident_owner_but_excludes_dead_owner(self):
        world = StrategicWorld(4, regimes=('neo_monarchy',) * 3)
        owner = next(p for p in world.living(society=0, adult=True)
                     if world.societies[0]['holdings'][p.pid])
        owner.society, owner.group = 1, 2
        world.societies[0]['migration_out'] += 1
        world.societies[1]['migration_in'] += 1
        self.assertIn(owner.pid, {p.pid for p, _ in world.electorate(0)})
        world._kill(owner, 'audit')
        self.assertNotIn(owner.pid, {p.pid for p, _ in world.electorate(0)})
        world.check()

    def test_unaffordable_funding_plan_has_no_partial_debits(self):
        world = StrategicWorld(7)
        before = deepcopy(world.report())
        self.assertIsNone(world._funding_plan(0, world.inventory() + 1))
        self.assertEqual(before, world.report())
        world.check()

    def test_compulsory_funding_is_exact_and_preserves_meal_reserves(self):
        world = StrategicWorld(7)
        amount = 10
        before = world.inventory()
        plan = world._funding_plan(0, amount)
        self.assertIsNotNone(plan)
        self.assertEqual(plan['bank'] + sum(plan['private'].values()), amount)
        world._execute_funding(plan, 'conflict_defense')
        self.assertEqual(world.inventory(), before - amount)
        self.assertEqual(world.outflows['conflict_defense'], amount)
        self.assertTrue(all(p.food >= 2 for p in world.living(society=0)))
        world.check()

    def test_treaty_bilateral_rejection_does_not_strand_a_deposit(self):
        world = StrategicWorld(7, regimes=('resident_vote',) * 3)
        world._treaty_scores = lambda si, other, funding, bond: {
            p.pid: 1. if si == 0 else -1. for p in world.living(adult=True)}
        before = (world.inventory(), [p.food for p in world.people.values()],
                  [s['bank'] for s in world.societies], dict(world.outflows))
        world._negotiate_treaties()
        self.assertFalse(world.treaties)
        self.assertEqual(before, (world.inventory(), [p.food for p in world.people.values()],
                                  [s['bank'] for s in world.societies], dict(world.outflows)))
        world.check()

    def test_treaty_escrow_is_a_stock_and_expiry_refunds_exactly_once(self):
        config = StrategicConfig(institutional_authorization=False,
                                 treaty_bond=4, treaty_negotiation_cost=1)
        world = StrategicWorld(7, config)
        before = world.inventory()
        reputations = {pid: identity.reputation for pid, identity in world.identities.items()}
        world._negotiate_treaties()
        self.assertEqual(len(world.treaties), 3)
        self.assertEqual(reputations, {pid: identity.reputation
                                      for pid, identity in world.identities.items()})
        escrow = sum(sum(t['escrow'].values()) for t in world.treaties)
        self.assertEqual(escrow, 6 * config.treaty_bond)
        self.assertEqual(world.inventory(), before - 6 * config.treaty_negotiation_cost)
        world.check()
        world._phase_tick = config.treaty_duration
        world._settle_treaties()
        self.assertEqual(sum(s['bank'] for s in world.societies), escrow)
        self.assertFalse(any(sum(t['escrow'].values()) for t in world.treaties))
        settled = deepcopy(world.report())
        world._settle_treaties()
        self.assertEqual(settled, world.report())
        self.assertEqual(world.inventory(), before - 6 * config.treaty_negotiation_cost)
        world.check()

    def test_agreement_is_breachable_not_forced_peace(self):
        config = StrategicConfig(institutional_authorization=False,
            initial_food=30, treaty_bond=1, treaty_negotiation_cost=0,
            opportunity_cost_weight=0., uncertainty_aversion=0.,
            casualty_probability=0., raid_cost=0,
            ideology_raid_values=(100.,) * 4, ideology_promise_costs=(0.,) * 4)
        world = StrategicWorld(9, config)
        before = world.inventory()
        world._negotiate_treaties()
        self.assertEqual(len(world.treaties), 3)
        world._raids()
        self.assertGreater(world.conflict_metrics['raids'], 0)
        self.assertGreater(world.strategic_metrics['treaty_breaches'], 0)
        self.assertEqual(world.inventory(), before)
        breached = next(t for t in world.treaties if t['status'] == 'breached')
        settled = deepcopy(world.report())
        with self.assertRaises(ValueError):
            world._breach_treaty(breached['id'], breached['aggressor'])
        self.assertEqual(settled, world.report())
        world.check()

    def _world_with_loan(self):
        world = StrategicWorld(5, StrategicConfig(ideology_solidarity=(1.,) * 4))
        borrower = world.people[0]
        world.societies[borrower.society]['bank'] += borrower.food
        borrower.food = 0
        before = world.inventory()
        world._credit_phase()
        self.assertEqual(len(world.credits), 1)
        self.assertEqual(world.credits[0]['principal'], 2)
        self.assertEqual(world.inventory(), before)
        self.assertEqual(borrower.food, 2)
        world.check()
        return world, borrower, world.credits[0]

    def test_credit_principal_and_repayment_transfer_actual_food_once(self):
        world, borrower, loan = self._world_with_loan()
        bank = world.societies[borrower.society]
        bank['bank'] -= 2
        borrower.food += 2
        lender = world.people[loan['lender']]
        lender_before, total_before = lender.food, world.inventory()
        world._credit_phase()
        self.assertEqual(loan['status'], 'repaid')
        self.assertEqual(loan['outstanding'], 0)
        self.assertEqual(lender.food, lender_before + 2)
        self.assertEqual(borrower.food, 2)
        self.assertEqual(world.inventory(), total_before)
        settled = deepcopy(world.report())
        world._credit_phase()
        self.assertEqual(settled, world.report())
        world.check()

    def test_credit_default_writes_claim_off_without_destroying_food(self):
        world, borrower, loan = self._world_with_loan()
        total_before, outflows = world.inventory(), dict(world.outflows)
        world._phase_tick = loan['due']
        world._credit_phase()
        self.assertEqual(loan['status'], 'defaulted')
        self.assertEqual(loan['outstanding'], 0)
        self.assertEqual(loan['written_off'], loan['principal'])
        self.assertEqual(world.inventory(), total_before)
        self.assertEqual(world.outflows, outflows)
        world.check()

    def test_credit_partial_repayment_and_default_balance_principal(self):
        world, borrower, loan = self._world_with_loan()
        world.societies[borrower.society]['bank'] -= 1
        borrower.food += 1
        before = world.inventory()
        world._phase_tick = loan['due']
        world._credit_phase()
        self.assertEqual(loan['written_off'], 1)
        self.assertEqual(world.strategic_metrics['credit_repaid'], 1)
        self.assertEqual(world.strategic_metrics['credit_defaulted'], 1)
        self.assertEqual(world.inventory(), before)
        world.check()

    def test_dead_lender_repayment_goes_to_named_estate_treasury(self):
        world, borrower, loan = self._world_with_loan()
        lender = world.people[loan['lender']]
        world._kill(lender, 'audit')
        world.societies[borrower.society]['bank'] -= 2
        borrower.food += 2
        estate = world.societies[loan['lender_society']]
        bank_before, total_before = estate['bank'], world.inventory()
        world._credit_phase()
        self.assertEqual(estate['bank'], bank_before + 2)
        self.assertEqual(lender.food, 0)
        self.assertEqual(world.inventory(), total_before)
        world.check()

    def test_dead_borrower_writes_off_claim_without_erasing_estate(self):
        world, borrower, loan = self._world_with_loan()
        total_before = world.inventory()
        world._kill(borrower, 'audit')
        bank_before = world.societies[borrower.society]['bank']
        world._credit_phase()
        self.assertEqual(loan['status'], 'defaulted')
        self.assertEqual(loan['written_off'], loan['principal'])
        self.assertEqual(world.societies[borrower.society]['bank'], bank_before)
        self.assertEqual(world.inventory(), total_before)
        world.check()

    def test_disabled_learning_does_not_change_policy_even_when_raids_occur(self):
        config = StrategicConfig(policy_learning=False, institutional_authorization=False,
            opportunity_cost_weight=0., uncertainty_aversion=0., casualty_probability=0.,
            raid_cost=0, treaty_mode='none', ideology_raid_values=(100.,) * 4)
        world = StrategicWorld(9, config)
        before = deepcopy(world.conflict_policy)
        world._raids()
        self.assertGreater(world.conflict_metrics['raids'], 0)
        world._learn_policy()
        self.assertEqual(world.conflict_policy, before)
        self.assertEqual(world.strategic_metrics['policy_updates'], 0)
        self.assertEqual(world.strategic_metrics['policy_copies'], 0)
        world.check()

    def test_newborn_without_first_meal_does_not_trigger_poor_policy_imitation(self):
        config = StrategicConfig(policy_cultural_learning=1., policy_learning_rate=0.)
        first, second = StrategicWorld(2, config), StrategicWorld(2, config)
        # A funded newborn counterfactual: adults have identical actual nutrition
        # in both worlds, so a child who has not eaten must not depress the score.
        parent, other = second.people[0], second.people[1]
        child = replace(parent, pid=second.next_id, age=0, food=0,
                        parents=(parent.pid, other.pid), nutrition=0,
                        offspring=0, matured_offspring=0)
        second.people[child.pid] = child
        second.next_id += 1
        parent.food -= 2
        other.food -= 2
        parent.offspring += 1
        other.offspring += 1
        second.outflows['reproduction'] += 4
        second.groups[child.group]['births'] += 1
        second.societies[child.society]['births'] += 1
        second.gene_events['birth_inherited_' + str(child.gene)] += 1
        second._sync_identities()
        for world in (first, second):
            for index, policy in enumerate(world.conflict_policy):
                policy['raid_return_bias'] = float(index)
            world._learn_policy()
            world.check()
        self.assertEqual(first.conflict_policy, second.conflict_policy)
        self.assertEqual(first.strategic_metrics['policy_copies'], 0)
        self.assertEqual(second.strategic_metrics['policy_copies'], 0)

    def test_hungry_child_is_not_assumed_to_accept_a_credit_contract(self):
        world = StrategicWorld(5, StrategicConfig(ideology_solidarity=(1.,) * 4))
        child = world.people[0]
        child.age = 0
        world.societies[child.society]['bank'] += child.food
        child.food = 0
        world._credit_phase()
        self.assertFalse(world.credits)
        self.assertEqual(child.food, 0)
        world.check()

    def test_public_work_loss_is_shared_not_charged_as_a_private_wage(self):
        config = StrategicConfig(genetic_strength=0., ideology_preferences_enabled=False,
            casualty_probability=0., uncertainty_aversion=0., raid_cost=0,
            intelligence_noise=0., treaty_mode='none')
        world = StrategicWorld(1, config, initial_override={'culture': 'C'})
        party = world.living(group=0, adult=True)[:config.raid_party_size]
        forecast = world.forecast_raid(party, 2)
        self.assertTrue(all(value == 0 for value in forecast['private_work_costs'].values()))
        self.assertGreater(forecast['public_work_cost'], 0)
        scores = world.raid_utilities(party, forecast)
        public_loss = forecast['public_work_cost'] / len(world.living(society=0))
        expected_loot = forecast['estimated_probability'] * forecast['loot'] / len(party)
        for soldier in party:
            self.assertAlmostEqual(scores[soldier.pid], expected_loot - public_loss)
        for resident in world.living(society=0, adult=True):
            if resident not in party:
                self.assertAlmostEqual(scores[resident.pid], -public_loss)

    def test_exact_current_signal_can_disagree_with_history_biased_belief(self):
        world = StrategicWorld(4, StrategicConfig(intelligence_noise=0.))
        party = world.living(group=0, adult=True)[:world.config.raid_party_size]
        world.conflict_policy[0].update(successes=9., failures=1., observations=10)
        forecast = world.forecast_raid(party, 2, observe=True)
        self.assertNotEqual(forecast['estimated_probability'], forecast['actual_probability'])

    def test_ancestry_renaming_has_no_innate_productivity_or_strength_effect(self):
        config = StrategicConfig(horizon=8, trace=True)
        worlds = [StrategicWorld(31, config), StrategicWorld(31, config)]
        for person in worlds[1].people.values():
            person.tag = (person.tag + 1) % 4
        for identity in worlds[1].identities.values():
            identity.ancestry = (identity.ancestry + 1) % 4
        for world in worlds:
            for _ in range(config.horizon):
                world.step()
        first, second = (world.report() for world in worlds)
        for key in ('ledger', 'societies', 'groups', 'conflict_metrics',
                    'group_conflict', 'strategic_metrics', 'gene_events'):
            self.assertEqual(first[key], second[key], key)

    def test_extreme_cost_and_mortality_runs_keep_physical_and_demographic_ledgers(self):
        variants = (
            dict(casualty_probability=1., casualty_aversion=0., raid_cost=0,
                 raid_probability=1., defense_investment=0),
            dict(initial_food=0, raid_cost=0, theft_cost=0,
                 defense_investment=100, badge_cost=100),
            dict(defense_investment=100, verification_cost=100, raid_cost=100),
        )
        for environment in ('abundant', 'constrained', 'scarce'):
            for options in variants:
                with self.subTest(environment=environment, options=options):
                    result = run(42, StrategicConfig(
                        horizon=18, environment=environment, trace=True, **options))
                    ledger = result['ledger']
                    self.assertEqual(ledger['balance'], 0)
                    self.assertEqual(ledger['initial'] + ledger['renewable_input'],
                                     ledger['remaining'] + sum(ledger['outflows'].values()))
                    self.assertEqual(sum(s['initial_population'] + s['births'] - s['deaths']
                                         for s in result['societies']),
                                     result['final_population'])
                    for person in result['individuals']:
                        self.assertGreaterEqual(person['food'], 0)
                        if not person['alive']:
                            self.assertEqual(person['food'], 0)


if __name__ == '__main__':
    unittest.main()
