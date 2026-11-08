"""Paid defense in real accounts and replay, without dynamic-equilibrium claims."""
from copy import deepcopy
from dataclasses import replace
import json
import unittest
from institutional_lab.coalition_paths import enumerate_equilibrium_paths, replay_equilibrium_path
from institutional_lab.strategic_defense_game import Incumbent, Guard, MobilizationGame, continuation_profiles
from institutional_lab.strategic_defense_bridge_game import DefenseCoalitionGame, mobilization_game
from institutional_lab.strategic_defense_game import continuation_nash, profitable_unilateral_deviations, Profile
from institutional_lab.coalition_enforcement_game import SecurityActor
from tests import test_coalition_enforcement_bridge as bridge_tests


class StrategicDefenseBridgeTests(unittest.TestCase):
    def fixture(self, *, no_pure=False, selection='most_participation'):
        w, r, a, s, config = bridge_tests.CoalitionBridgeTests().setup_world(selection=selection)
        w.people[a[0]].food -= 8
        w.people[r].food += 8
        for row in config['actors']:
            row.update(lawful_value_after_comply=4 if no_pure else 2,
                       capture_value_after_comply=-5 if no_pure else -3,
                       lawful_value_after_harm=4 if no_pure else 2,
                       capture_value_after_harm=-5 if no_pure else -3)
        if not no_pure:
            config['actors'][0]['force'] = 3
            config['actors'][1].update(force=2,lawful_value_after_comply=-3,
                lawful_value_after_harm=-3,capture_value_after_comply=2,capture_value_after_harm=2)
        w.configure_security_coalition(0, **config)
        w.configure_strategic_defense(0, incumbents={r:dict(force=2 if no_pure else 1,
            mobilization_cost=1,office_value=5)})
        return w,r,a,s,config

    def run_round(self,w):
        return bridge_tests.CoalitionBridgeTests().run_round(w)

    def test_actual_incumbent_and_guards_pay_even_for_failed_challenge(self):
        w,r,a,s,_ = self.fixture()
        before = {pid:w.people[pid].food for pid in [r]+a}
        event = self.run_round(w)
        self.assertEqual(event['selected'], ['mobilize','support_order','support_capture'])
        self.assertEqual(event['mode'], 'strategic_defense')
        self.assertEqual(event['equilibrium_count'],2)
        self.assertEqual(w.executives[0],r)
        self.assertEqual(event['operation_spent'],3)
        self.assertEqual(event['incumbent_spent'],1)
        self.assertEqual(event['incumbent_payoff'],'4')
        self.assertEqual(event['incumbent_force'],1)
        self.assertIn(0,w.pending_removals)
        for pid in [r]+a:
            self.assertEqual(before[pid]-w.people[pid].food,1)
            self.assertIn((w.tick,pid),w._enforcement_commitments)
        self.assertIsNone(event['profitable_joint_deviations'])

    def test_incumbent_stand_down_does_not_supply_free_force_or_commitment(self):
        w,r,a,s,_ = self.fixture(selection='least_participation')
        event = self.run_round(w)
        self.assertEqual(event['selected'], ['stand_down','support_order','stand_down'])
        self.assertEqual(w.executives[0],s)
        self.assertEqual(event['incumbent_spent'],0)
        self.assertEqual(event['incumbent_force'],0)
        self.assertNotIn((w.tick,r),w._enforcement_commitments)
        self.assertEqual(w.enforcement_states[0]['treasury_custodian'],s)
        self.assertNotIn(0,w.pending_removals)

    def test_incumbent_has_no_treasury_credit(self):
        w,r,a,s,_ = self.fixture()
        amount = w.people[r].food-2
        w.people[r].food -= amount
        w.societies[0]['bank'] += amount
        event = self.run_round(w)
        self.assertEqual(event['incumbent_budget'],0)
        self.assertEqual(event['incumbent_action'],'stand_down')
        self.assertEqual(w.executives[0],s)

    def test_world_check_counts_incumbent_commitments_even_without_guard_attempt(self):
        w,r,a,s,config=self.fixture()
        # Zero-cost incumbent indifference creates a legitimate solo defense
        # profile; negative guard values/costs leave the guards down.
        for row in config['actors']:
            row.update(force=0,lawful_value_after_harm=-10,capture_value_after_harm=-10)
        w.configure_security_coalition(0,**config)
        w.configure_strategic_defense(0,incumbents={r:dict(force=1,mobilization_cost=0,office_value=5)})
        event=self.run_round(w)
        self.assertEqual(event['incumbent_action'],'mobilize')
        self.assertFalse(event['attempted'])
        self.assertEqual(event['operation_spent'],0)
        w.mechanism_events.append(deepcopy(event))
        with self.assertRaisesRegex(RuntimeError,'capacity committed twice'):
            w.check()

    def test_paid_defense_depletion_changes_next_round_feasibility(self):
        w,r,a,s,_=self.fixture()
        excess=w.people[r].food-3
        w.people[r].food-=excess
        w.societies[0]['bank']+=excess
        first=self.run_round(w)
        self.assertEqual(first['incumbent_action'],'mobilize')
        self.assertEqual(w.people[r].food,2)
        w.tick+=1
        second=self.run_round(w)
        self.assertEqual(second['incumbent_budget'],0)
        self.assertTrue(second['incumbent_available'])
        self.assertEqual(second['incumbent_action'],'stand_down')
        self.assertEqual(w.executives[0],s)

    def test_unavailable_zero_cost_incumbent_cannot_mobilize(self):
        for reason in ('displaced','committed','hungry','immature'):
            w,r,a,s,_ = self.fixture()
            w.configure_strategic_defense(0,incumbents={r:dict(force=100,mobilization_cost=0,office_value=5)})
            if reason=='displaced': w._displaced.add(r)
            elif reason=='committed': w._enforcement_commitments.add((w.tick,r))
            elif reason=='hungry': w.people[r].hunger=2
            else: w.people[r].age=0
            event = self.run_round(w)
            self.assertFalse(event['incumbent_available'])
            self.assertTrue(all(p[0]=='stand_down' for p in event['all_history_equilibria']['harm']))

    def test_no_pure_round_is_unplayed_not_status_quo_equilibrium(self):
        w,r,a,s,_ = self.fixture(no_pure=True)
        before={pid:w.people[pid].food for pid in [r]+a}
        event=self.run_round(w)
        self.assertEqual(event['coordination_status'],'unresolved_no_pure_equilibrium')
        self.assertIsNone(event['selected'])
        self.assertEqual(event['operation_spent'],0)
        self.assertEqual(before,{pid:w.people[pid].food for pid in [r]+a})
        self.assertIn(0,w.pending_removals)

    def test_no_pure_branch_stops_without_final_report(self):
        w,*_=self.fixture(no_pure=True)
        result=enumerate_equilibrium_paths(w,2)
        self.assertEqual(result['paths'],[])
        path,=result['unresolved']
        self.assertEqual(path['completed_ticks'],0)
        self.assertIsNone(path['final_report'])
        self.assertEqual(path,replay_equilibrium_path(w,2,[]))

    def test_all_branches_replay_check_both_players_and_journal_costs(self):
        w,r,a,s,_ = self.fixture()
        before=json.dumps(w.report(),sort_keys=True)
        rng=w.rng.getstate()
        result=enumerate_equilibrium_paths(w,2)
        self.assertGreaterEqual(len(result['paths']),2)
        for path in result['paths']:
            self.assertEqual(path,replay_equilibrium_path(w,2,path['choices']))
            total=0
            for witness in path['witnesses']:
                spec=deepcopy(witness['game'])
                spec['actors']=tuple(SecurityActor(**x) for x in spec['actors'])
                spec['incumbent']=Incumbent(**spec['incumbent'])
                game=mobilization_game(DefenseCoalitionGame(**spec),witness['history'])
                selected=Profile(witness['selected'][0],witness['selected'][1:])
                self.assertIn(selected,continuation_nash(game))
                self.assertEqual(profitable_unilateral_deviations(game,selected),())
                total+=int(witness['outcome']['total_operation_spent'])
            self.assertEqual(total,path['rows'][-1]['outflows']['executive_enforcement'])
            paid=[e for e in path['journal'] if e.get('cause') in
                  ('incumbent_defense_operation','coalition_enforcement_operation')]
            self.assertEqual(total,sum(e['amount'] for e in paid))
            self.assertTrue(all(row['conservation'] for row in path['rows']))
        self.assertEqual(before,json.dumps(w.report(),sort_keys=True))
        self.assertEqual(rng,w.rng.getstate())
        json.dumps(result)

    def test_capability_does_not_transfer_with_office(self):
        w,r,a,s,_=self.fixture(selection='least_participation')
        self.run_round(w)
        self.assertEqual(w.executives[0],s)
        w.tick+=1
        event=self.run_round(w)
        self.assertFalse(event['incumbent_available'])
        self.assertEqual(event['incumbent_action'],'stand_down')
        self.assertEqual(event['ruler_force'],0)

    def test_unavailable_guards_and_lawful_nominee_remove_actions(self):
        w,r,a,s,_=self.fixture()
        w._displaced.add(a[0])
        w.people[s].age=0
        event=self.run_round(w)
        for profiles in event['all_history_equilibria'].values():
            for profile in profiles:
                self.assertEqual(profile[1],'stand_down')
                self.assertNotIn('support_order',profile)

    def test_configuration_is_atomic_and_reconfiguring_coalition_resets_opt_in(self):
        w,r,a,s,config=self.fixture()
        before=deepcopy(w.coalition_enforcement_scenarios)
        for bad in ({True:dict(force=1,mobilization_cost=1,office_value=5)},
                    {r:dict(force=1.5,mobilization_cost=1,office_value=5)},
                    {r:dict(force=1,mobilization_cost=1,office_value=-1)}):
            with self.assertRaises(ValueError):w.configure_strategic_defense(0,incumbents=bad)
            self.assertEqual(before,w.coalition_enforcement_scenarios)
        w.configure_security_coalition(0,**config)
        self.assertNotIn('strategic_defense',w.coalition_enforcement_scenarios[0])
        self.assertEqual(self.run_round(w)['mode'],'security_coalition')

    def test_standalone_availability_validation_and_zero_cost_gate(self):
        game=MobilizationGame((Guard(1,1,0,0,1,1,False),Guard(2,1,0,0,1,1)),
            Incumbent(5,0,0,5,False),2,False)
        self.assertEqual(len(continuation_profiles(game)),2)
        for profile in continuation_profiles(game):
            self.assertEqual(profile.incumbent,'stand_down')
            self.assertEqual(profile.guards[0],'stand_down')
            self.assertNotIn('support_order',profile.guards)
        for obj,kwargs in ((game,dict(lawful_available=1)),(game.incumbent,dict(available=1)),
                           (game.guards[0],dict(available=1))):
            with self.assertRaises(TypeError):replace(obj,**kwargs)


if __name__=='__main__':unittest.main()
