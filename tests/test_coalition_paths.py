"""Synthetic finite-path enumeration and fail-closed replay controls."""
from copy import deepcopy
import json
import unittest

from institutional_lab.coalition_enforcement_game import (
    CoalitionEnforcementGame, SecurityActor, available_actor_actions,
    continuation_nash, terminal_outcome)
from institutional_lab.coalition_paths import (
    enumerate_equilibrium_paths, replay_equilibrium_path,
    ExplorationLimitError, ReplayMismatchError)
from tests import test_coalition_enforcement_bridge as bridge_tests


def fixture(**kwargs):
    return bridge_tests.CoalitionBridgeTests().setup_world(**kwargs)


def clone(world):
    return deepcopy(world, {id(world.technology): world.technology})


class CoalitionPathTests(unittest.TestCase):
    def test_all_four_three_actor_paths_not_deduplicated_by_controller(self):
        w, ruler, actors, successor, _ = fixture(count=3)
        result = enumerate_equilibrium_paths(w, 1)
        self.assertEqual(result['status'], 'exhaustive')
        self.assertEqual(len(result['paths']), 4)
        self.assertEqual(sorted(p['rows'][-1]['controllers'][0] for p in result['paths']),
                         [ruler, successor, successor, successor])
        profiles = {tuple(p['witnesses'][0]['selected']) for p in result['paths']}
        self.assertEqual(profiles, {('stand_down',)*3,
            ('stand_down','support_order','support_order'),
            ('support_order','stand_down','support_order'),
            ('support_order','support_order','stand_down')})

    def test_multitick_paths_and_exact_replay(self):
        w, *_ = fixture()
        result = enumerate_equilibrium_paths(w, 3)
        self.assertGreater(len(result['paths']), 2)
        for path in result['paths']:
            self.assertEqual(replay_equilibrium_path(w, 3, path['choices']), path)
            self.assertEqual(path['completed_ticks'], 3)
            self.assertTrue(all(row['conservation'] for row in path['rows']))
        json.dumps(result)

    def test_world_and_rng_isolated_across_success_caps_and_replay(self):
        w, *_ = fixture()
        before = json.dumps(w.report(), sort_keys=True)
        rng_before = w.rng.getstate()
        first = enumerate_equilibrium_paths(w, 2)
        with self.assertRaises(ExplorationLimitError):
            enumerate_equilibrium_paths(w, 2, max_paths=1)
        self.assertEqual(first, enumerate_equilibrium_paths(w, 2))
        self.assertEqual(w.rng.getstate(), rng_before)
        self.assertEqual(json.dumps(w.report(), sort_keys=True), before)
        self.assertFalse(hasattr(w, '_coalition_profile_selector'))

    def test_witness_profiles_have_no_profitable_unilateral_deviation(self):
        w, *_ = fixture(count=3)
        for path in enumerate_equilibrium_paths(w, 2)['paths']:
            for witness in path['witnesses']:
                spec = deepcopy(witness['game'])
                spec['actors'] = tuple(SecurityActor(**a) for a in spec['actors'])
                game = CoalitionEnforcementGame(**spec)
                profile = tuple(witness['selected'])
                history = witness['history']
                self.assertEqual([list(p) for p in continuation_nash(game, history)], witness['equilibria'])
                actual = terminal_outcome(game, history, profile)
                for i in range(len(game.actors)):
                    for action in available_actor_actions(game, i):
                        changed = profile[:i] + (action,) + profile[i+1:]
                        self.assertGreaterEqual(actual.actor_payoffs[i],
                            terminal_outcome(game, history, changed).actor_payoffs[i])

    def test_resource_journals_match_individual_costs(self):
        w, *_ = fixture(count=3)
        for path in enumerate_equilibrium_paths(w, 2)['paths']:
            expected = sum(int(x['outcome']['total_operation_spent']) for x in path['witnesses'])
            self.assertEqual(path['rows'][-1]['outflows']['executive_enforcement'], expected)
            paid = [e for e in path['journal'] if e.get('cause') == 'coalition_enforcement_operation']
            self.assertEqual(sum(e['amount'] for e in paid), expected)
            expected_by_actor = {}
            for witness in path['witnesses']:
                for actor, cost in zip(witness['game']['actors'], witness['outcome']['operation_spent']):
                    source = f"person:{actor['actor_id']}"
                    expected_by_actor[source] = expected_by_actor.get(source, 0) + int(cost)
            for source, cost in expected_by_actor.items():
                self.assertEqual(sum(e['amount'] for e in paid if e['source'] == source), cost)
            events = [e for e in path['events'] if e.get('mode') == 'security_coalition']
            self.assertEqual(sum(e['operation_spent'] for e in events), expected)
            for witness, event in zip(path['witnesses'], events):
                self.assertEqual(event['selected'], witness['selected'])
                self.assertEqual(event['selection_policy'], 'explicit_verified_profile')
                self.assertEqual([str(a['budget']) for a in event['actors']],
                                 [a['budget'] for a in witness['game']['actors']])

    def test_default_policy_trajectories_are_contained(self):
        for selection in ('least_participation', 'most_participation'):
            w, *_ = fixture(count=3, selection=selection)
            ordinary = clone(w)
            for _ in range(3):
                ordinary.step()
            expected = [(e['tick'],e['group'],e['selected']) for e in ordinary.mechanism_events
                        if e.get('mode') == 'security_coalition']
            paths = enumerate_equilibrium_paths(w, 3)['paths']
            matches = [p for p in paths if [(e['tick'],e['group'],e['selected']) for e in p['events']
                       if e.get('mode') == 'security_coalition'] == expected]
            self.assertEqual(len(matches), 1)
            # Only selection-disclosure metadata differs from ordinary execution.
            actual = deepcopy(matches[0]['final_report'])
            def normalize(value):
                if isinstance(value, dict):
                    if value.get('mode') == 'security_coalition':
                        value['selection_policy'] = selection
                        value['selection_tie_rule'] = ('configured actor roster order; lexicographic '
                            'stand_down then support_order then support_capture')
                    for item in value.values(): normalize(item)
                elif isinstance(value, list):
                    for item in value: normalize(item)
            normalize(actual)
            self.assertEqual(actual, ordinary.report())

    def test_no_pure_stops_before_claiming_a_complete_tick_or_equilibrium(self):
        w, _, _, _, config = fixture(ruler_force=2)
        for row in config['actors']: row.update(force=3, operation_cost=3)
        config['actors'][0].update(lawful_value_after_harm=-4,capture_value_after_harm=2)
        config['actors'][1].update(lawful_value_after_harm=5,capture_value_after_harm=3)
        w.configure_security_coalition(0, **config)
        result = enumerate_equilibrium_paths(w, 4)
        self.assertFalse(result['horizon_complete'])
        self.assertEqual(result['paths'], [])
        path, = result['unresolved']
        self.assertEqual(path['status'], 'unresolved_no_pure_equilibrium')
        self.assertEqual(path['frontier']['equilibria'], [])
        self.assertEqual(path['completed_ticks'], 0)
        self.assertIsNone(path['final_report'])
        self.assertTrue(path['partial_tick'])
        self.assertEqual(path, replay_equilibrium_path(w, 4, []))

    def test_replay_rejects_missing_extra_changed_and_non_equilibrium_choices(self):
        w, *_ = fixture()
        path = enumerate_equilibrium_paths(w, 1)['paths'][0]
        for choices in ([], path['choices']*2,
                        [dict(context_sha256='wrong', profile=['stand_down']*2)],
                        [dict(path['choices'][0], profile=['support_order','stand_down'])]):
            with self.assertRaises(ReplayMismatchError):
                replay_equilibrium_path(w, 1, choices)

    def test_limits_fail_closed_and_validate_types(self):
        w, *_ = fixture(count=3)
        for limits in (dict(max_replays=1),dict(max_paths=1)):
            with self.assertRaises(ExplorationLimitError):
                enumerate_equilibrium_paths(w, 1, **limits)
        for ticks in (-1,33,True,1.5):
            with self.assertRaises(ValueError): enumerate_equilibrium_paths(w,ticks)
        for limits in (dict(max_replays=True),dict(max_paths=0),dict(max_replays=10001)):
            with self.assertRaises(ValueError): enumerate_equilibrium_paths(w,1,**limits)

    def test_custom_controller_closure_is_rejected_before_any_side_effect(self):
        from institutional_lab.integrated_society import integrated_controller
        w, *_ = fixture()
        w.external_calls = []
        def controller(copied_world):
            w.external_calls.append(copied_world.tick)
            return integrated_controller(copied_world)
        w.resource_controller = controller
        for run in (lambda: enumerate_equilibrium_paths(w, 1),
                    lambda: replay_equilibrium_path(w, 1, [])):
            with self.assertRaisesRegex(ValueError, 'custom controllers'):
                run()
        self.assertEqual(w.external_calls, [])
        self.assertEqual(w.tick, 0)

    def test_instance_method_overrides_and_subclasses_fail_closed(self):
        from institutional_lab.integrated_society import IntegratedSocietyWorld
        w, *_ = fixture()
        w.step = lambda: None
        with self.assertRaisesRegex(ValueError, 'instance callbacks'):
            enumerate_equilibrium_paths(w, 1)
        del w.step
        class CustomWorld(IntegratedSocietyWorld):
            pass
        w.__class__ = CustomWorld
        with self.assertRaisesRegex(ValueError, 'not a subclass'):
            enumerate_equilibrium_paths(w, 1)

    def test_zero_horizon_has_one_empty_path(self):
        w, *_ = fixture()
        path, = enumerate_equilibrium_paths(w,0)['paths']
        self.assertEqual(path['choices'], [])
        self.assertEqual(path['final_report'], w.report())

    def test_sequential_groups_branch_within_same_tick(self):
        w, *_ = fixture()
        ruler = w.executives[1]
        others = [p.pid for p in w.living(group=1,adult=True) if p.pid != ruler]
        w.configure_security_coalition(1,actors=[dict(actor_id=pid,force=1,operation_cost=0,
            lawful_value_after_harm=3,capture_value_after_harm=-10) for pid in others[:2]],
            successor=others[2],capture_candidate=others[1],ruler_force=1)
        w.pending_removals[1] = dict(pid=ruler,effective_tick=1)
        paths = enumerate_equilibrium_paths(w,1)['paths']
        self.assertGreater(len(paths),2)
        for path in paths:
            self.assertEqual([x['group'] for x in path['witnesses']], [0,1])
            self.assertEqual([x['tick'] for x in path['witnesses']], [1,1])
            self.assertEqual(replay_equilibrium_path(w,1,path['choices']), path)

    def test_capture_incumbent_is_not_recruited_back_into_roster(self):
        w, _, actors, _, config = fixture()
        for row in config['actors']:
            row.update(lawful_value_after_harm=-10,capture_value_after_harm=3)
        w.configure_security_coalition(0, **config)
        paths = enumerate_equilibrium_paths(w,2)['paths']
        captured = [p for p in paths if p['witnesses'][0]['selected'] == ['support_capture']*2]
        self.assertTrue(captured)
        for path in captured:
            self.assertFalse(path['witnesses'][1]['game']['actors'][-1]['available'])
            self.assertEqual([a['actor_id'] for a in path['witnesses'][1]['game']['actors']], actors)

    def test_age_death_changes_next_tick_feasible_profiles(self):
        w, _, actors, _, _ = fixture()
        w.people[actors[0]].age = w.config.maximum_age - 2
        for path in enumerate_equilibrium_paths(w, 2)['paths']:
            first, second = path['witnesses']
            self.assertTrue(first['game']['actors'][0]['available'])
            self.assertFalse(second['game']['actors'][0]['available'])
            self.assertTrue(all(p[0] == 'stand_down' for p in second['equilibria']))

    def test_depletion_changes_affordability_and_actual_controller(self):
        w, ruler, actors, _, config = fixture(ruler_force=0)
        config['actors'][0].update(lawful_value_after_harm=2,capture_value_after_harm=-3)
        config['actors'][1].update(lawful_value_after_harm=-3,capture_value_after_harm=2)
        w.configure_security_coalition(0, **config)
        for pid in actors:
            amount = w.people[pid].food - 6
            w.people[pid].food -= amount
            w.societies[0]['bank'] += amount
        path, = enumerate_equilibrium_paths(w, 2)['paths']
        first, second = path['witnesses']
        self.assertEqual(first['selected'], ['support_order','support_capture'])
        self.assertEqual(second['game']['actors'][0]['budget'], '0')
        self.assertTrue(second['game']['actors'][0]['available'])
        self.assertEqual(second['selected'], ['stand_down','support_capture'])
        self.assertEqual(path['rows'][1]['controllers'][0], ruler)
        self.assertEqual(path['rows'][2]['controllers'][0], actors[1])

    def test_actual_migration_removes_roster_members_next_tick(self):
        from institutional_lab.integrated_society import build_integrated_world
        w = build_integrated_world(endogenous_enforcement=True,initial_food=24,
            founders_per_group=10,maximum_age=18,group_capacity=32,
            private_tax_per_adult=4,distribution_cash_limit=12,status_threshold=100)
        w.configure_security_coalition(0,actors=[dict(actor_id=pid,force=1,operation_cost=1,
            lawful_value_after_comply=-10,lawful_value_after_harm=-10,
            capture_value_after_comply=-10,capture_value_after_harm=-10) for pid in (4,5)],
            successor=3,capture_candidate=5,ruler_force=1)
        path, = enumerate_equilibrium_paths(w,2)['paths']
        moves = [e for e in path['events'] if e['event'] == 'migration_committed' and e['tick'] == 1]
        self.assertTrue(any(4 in e['household'] for e in moves))
        self.assertTrue(path['witnesses'][0]['game']['actors'][0]['available'])
        self.assertFalse(path['witnesses'][1]['game']['actors'][0]['available'])
        self.assertEqual(path['witnesses'][1]['equilibria'], [['stand_down','stand_down']])

    def test_later_group_no_pure_retains_prior_decision_as_partial_evidence(self):
        w, *_ = fixture()
        ruler = w.executives[1]
        others = [p.pid for p in w.living(group=1,adult=True) if p.pid != ruler]
        rows = [dict(actor_id=pid,force=3,operation_cost=3) for pid in others[:2]]
        rows[0].update(lawful_value_after_harm=-4,capture_value_after_harm=2)
        rows[1].update(lawful_value_after_harm=5,capture_value_after_harm=3)
        for pid in others[:2]:
            for donor in w.living(group=1,adult=True):
                if donor.pid not in others[:2]:
                    amount = min(2,max(0,donor.food-2))
                    donor.food -= amount
                    w.people[pid].food += amount
        w.configure_security_coalition(1,actors=rows,successor=others[2],
            capture_candidate=others[1],ruler_force=2)
        w.pending_removals[1] = dict(pid=ruler,effective_tick=1)
        result = enumerate_equilibrium_paths(w,2)
        self.assertEqual(result['paths'], [])
        self.assertEqual(len(result['unresolved']), 2)
        for path in result['unresolved']:
            self.assertEqual(path['frontier']['group'], 1)
            self.assertEqual(path['completed_ticks'], 0)
            self.assertEqual(len(path['witnesses']), 1)
            self.assertEqual(path['witnesses'][0]['group'], 0)
            self.assertIsNone(path['final_report'])
            self.assertEqual(replay_equilibrium_path(w,2,path['choices']), path)

    def test_weak_ties_are_not_pruned(self):
        w, _, _, _, config = fixture()
        for row in config['actors']:
            row.update(operation_cost=0,lawful_value_after_harm=0,capture_value_after_harm=0)
        w.configure_security_coalition(0, **config)
        result = enumerate_equilibrium_paths(w,1)
        self.assertEqual(len(result['paths']),9)


if __name__ == '__main__': unittest.main()
