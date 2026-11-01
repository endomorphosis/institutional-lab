"""Synthetic bounded coalition bridge controls; no empirical or ESS assertions."""
from fractions import Fraction
import json
import unittest
from institutional_lab.integrated_society import build_integrated_world


class CoalitionBridgeTests(unittest.TestCase):
    def setup_world(self, count=2, **kwargs):
        w=build_integrated_world(seed=5,endogenous_enforcement=True,conflict_enabled=False)
        ruler=w.executives[0]
        others=[p.pid for p in w.living(group=0,adult=True) if p.pid!=ruler]
        actors=others[:count];successor=others[count]
        # Real transfers, not created resources; preserve the existing buffer.
        for pid in actors:
            for person in w.living(group=0,adult=True):
                if person.pid not in actors:
                    amount=min(2,max(0,person.food-2))
                    person.food-=amount;w.people[pid].food+=amount
        rows=[dict(actor_id=pid,force=1,operation_cost=1,
            lawful_value_after_comply=-10,lawful_value_after_harm=3,
            capture_value_after_comply=-10,capture_value_after_harm=-10) for pid in actors]
        config=dict(actors=rows,successor=successor,capture_candidate=actors[-1],ruler_force=1)
        config.update(kwargs);w.configure_security_coalition(0,**config)
        w.pending_removals[0]=dict(pid=ruler,effective_tick=w.tick)
        return w,ruler,actors,successor,config

    def run_round(self,w):
        token=w.adapter_ledger.begin(w._accounts());w._enforcement_round(0)
        w.adapter_ledger.reconcile(token,w._accounts(),tick=w.tick,phase='test_coalition')
        w.check()
        return w.mechanism_events[-1]

    def test_two_coordination_equilibria_conservative_selection_and_joint_deviation(self):
        w,r,a,s,c=self.setup_world();e=self.run_round(w)
        self.assertEqual(w.executives[0],r)
        self.assertEqual(e['equilibrium_count'],2)
        self.assertEqual(e['selected'],['stand_down','stand_down'])
        self.assertTrue(e['profitable_joint_deviations'])
        self.assertEqual(e['operation_spent'],0)
        self.assertIn(0,w.pending_removals)

    def test_alternate_equilibrium_selection_pays_both_actual_accounts(self):
        w,r,a,s,c=self.setup_world(selection='most_participation')
        before={pid:w.people[pid].food for pid in a};e=self.run_round(w)
        self.assertEqual(w.executives[0],s)
        self.assertEqual(e['operation_spent'],2)
        self.assertEqual(e['participants'],a)
        for pid in a:self.assertEqual(w.people[pid].food,before[pid]-1)
        self.assertEqual(w.enforcement_states[0]['treasury_custodian'],s)
        self.assertNotIn(0,w.pending_removals)

    def test_three_actor_minimum_winning_coalitions_not_all_support(self):
        w,r,a,s,c=self.setup_world(count=3,selection='most_participation')
        e=self.run_round(w)
        self.assertEqual(e['equilibrium_count'],4) # stand-down + three pairs
        self.assertEqual(len(e['participants']),2)
        self.assertEqual(e['operation_spent'],2)
        self.assertEqual(sorted(e['actor_payoffs']),['2','2','3'])
        self.assertEqual(w.executives[0],s)

    def test_unaffordable_member_cannot_supply_pooled_force(self):
        w,r,a,s,c=self.setup_world(selection='most_participation')
        amount=max(0,w.people[a[1]].food-2)
        w.people[a[1]].food-=amount;w.societies[0]['bank']+=amount
        e=self.run_round(w)
        self.assertEqual(w.executives[0],r)
        self.assertEqual(e['selected'],['stand_down','stand_down'])
        self.assertEqual(e['operation_spent'],0)

    def test_displaced_and_zero_cost_unavailable_actors_stay_out(self):
        w,r,a,s,c=self.setup_world(selection='most_participation')
        c['actors'][1]['operation_cost']=0
        w.configure_security_coalition(0,**c);w._displaced.add(a[1])
        e=self.run_round(w)
        self.assertFalse(e['actors'][1]['available'])
        self.assertTrue(all(p[1]=='stand_down' for p in e['all_history_equilibria']['harm']))
        self.assertEqual(w.executives[0],r)

    def test_capture_requires_nominee_personal_support_and_changes_custody(self):
        w,r,a,s,c=self.setup_world(selection='most_participation')
        for row in c['actors']:
            row.update(lawful_value_after_harm=-10,capture_value_after_harm=3)
        w.configure_security_coalition(0,**c);e=self.run_round(w)
        self.assertEqual(e['selected'],['support_capture','support_capture'])
        self.assertEqual(w.executives[0],a[-1])
        self.assertEqual(w.enforcement_states[0]['treasury_custodian'],a[-1])
        self.assertEqual(w.enforcement_states[0]['capture_count'],1)
        w.tick+=1;self.run_round(w)
        self.assertEqual(w.executives[0],a[-1])
        self.assertEqual(w.enforcement_states[0]['capture_count'],1)

    def test_costly_rival_stalemate_is_not_free_standdown(self):
        w,r,a,s,c=self.setup_world(ruler_force=0)
        c['actors'][0].update(lawful_value_after_harm=2,capture_value_after_harm=-3)
        c['actors'][1].update(lawful_value_after_harm=-3,capture_value_after_harm=2)
        w.configure_security_coalition(0,**c);e=self.run_round(w)
        self.assertEqual(e['selected'],['support_order','support_capture'])
        self.assertEqual(e['operation_spent'],2)
        self.assertEqual(e['actor_payoffs'],['-1','-1'])
        self.assertEqual(w.executives[0],r)
        self.assertEqual(e['lawful_force'],e['capture_force'])

    def test_no_pure_equilibrium_is_explicit_unplayed_round(self):
        w,r,a,s,c=self.setup_world(ruler_force=2)
        for row in c['actors']:row.update(force=3,operation_cost=3)
        c['actors'][0].update(lawful_value_after_harm=-4,capture_value_after_harm=2)
        c['actors'][1].update(lawful_value_after_harm=5,capture_value_after_harm=3)
        w.configure_security_coalition(0,**c);before=w.inventory();e=self.run_round(w)
        self.assertEqual(e['equilibrium_count'],0)
        self.assertIsNone(e['selected']);self.assertIsNone(e['actor_payoffs'])
        self.assertEqual(e['coordination_status'],'unresolved_no_pure_equilibrium')
        self.assertEqual(w.inventory(),before);self.assertEqual(w.executives[0],r)
        self.assertEqual(w.enforcement_states[0]['last_allegiance'],'no_equilibrium_selected')

    def test_same_tick_replay_is_idempotent(self):
        w,r,a,s,c=self.setup_world(selection='most_participation');self.run_round(w)
        before=json.dumps(w.report(),sort_keys=True);w._enforcement_round(0)
        self.assertEqual(json.dumps(w.report(),sort_keys=True),before)

    def test_invalid_lawful_nominee_does_not_generate_order_capacity(self):
        w,r,a,s,c=self.setup_world(selection='most_participation')
        w.people[s].age=w.config.maturity-1;e=self.run_round(w)
        self.assertFalse(any('support_order' in p for p in e['all_history_equilibria']['harm']))
        self.assertEqual(w.executives[0],r)

    def test_fraction_utilities_json_safe_and_no_signal_not_authorization(self):
        w,r,a,s,c=self.setup_world(selection='most_participation')
        for row in c['actors']:row['lawful_value_after_comply']=Fraction(7,2)
        del w.pending_removals[0];w.configure_security_coalition(0,**c)
        json.dumps(w.report());e=self.run_round(w);json.dumps(w.report())
        self.assertEqual(e['dispute'],'coerced_installation')
        self.assertIsNone(e['legal_successor'])

    def test_reject_aliases_seizure_boolean_and_actor_bound(self):
        w,r,a,s,c=self.setup_world()
        for change in (dict(successor=a[0]),dict(capture_candidate=s),dict(seized_amount=1),
                       dict(seized_amount=True),dict(selection='owner_orders'),dict(actors=c['actors']*2)):
            with self.assertRaises(ValueError):w.configure_security_coalition(0,**(c|change))
        bad=[dict(row) for row in c['actors']];bad[0]['force']=True
        with self.assertRaises(ValueError):w.configure_security_coalition(0,**(c|dict(actors=bad)))

    def test_configuration_is_opt_in_and_does_not_relabel_v25(self):
        legacy=build_integrated_world(seed=5,endogenous_enforcement=True)
        self.assertNotIn('security_coalition',legacy.enforcement_report())
        w,r,a,s,c=self.setup_world()
        report=w.enforcement_report()
        self.assertIn('security_coalition',report)
        self.assertNotIn('coalition coordination',report['excluded'])
        self.assertTrue(all(not item.startswith('pivotal executor') for item in report['assumptions']))
        disabled=build_integrated_world()
        with self.assertRaises(ValueError):disabled.configure_security_coalition(0,**c)

    def test_regime_labels_do_not_change_coalition_response(self):
        outcomes=[]
        for label in ('hereditary','neo_monarchy','resident_vote'):
            w,r,a,s,c=self.setup_world(selection='most_participation')
            w.societies[0]['regime']=label;e=self.run_round(w)
            outcomes.append((w.executives[0],e['selected'],e['operation_spent']))
        self.assertEqual(outcomes,[outcomes[0]]*3)


if __name__=='__main__':unittest.main()
