"""Bounded integrated engine software controls, not a scientific assay."""
import json
import unittest
from dataclasses import replace
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld, build_integrated_world
from institutional_lab.integrated_ledger import AdapterLedger
from institutional_lab.circular_resources import ResourceTechnology, ResourceState, ResourcePlan, ResourceOrder, Recipe
from institutional_lab.circular_recruitment import TickPlan, SitePlan


class IntegratedCoreTests(unittest.TestCase):
    def test_rich_defaults_replay_and_conservation(self):
        a=build_integrated_world(seed=4);b=build_integrated_world(seed=4)
        self.assertTrue(a.config.conflict_enabled and a.config.resistance_enabled and a.config.social_genetics_enabled)
        for _ in range(8):
            a.step();b.step();a.check()
            self.assertEqual(a.report(),b.report())
        json.dumps(a.report())
        self.assertEqual(a.inventory()+sum(a.outflows.values()),a.initial_inventory+a.growth_total)
        self.assertTrue(a.adapter_ledger.scopes)
        self.assertTrue(a.harvest_attribution)
        self.assertTrue(any(x['destination']=='private_harvester' for x in a.harvest_attribution))
        for tick in range(1,9):
            phases=[x['phase'] for x in a.phase_events if x['tick']==tick]
            self.assertLess(phases.index('inherited_all_layers_complete'),phases.index('post_politics_tax_and_cash_settlement'))
            self.assertEqual(phases[-1],'final_audit')

    def test_legacy_conflicting_planner_and_exit_rejected(self):
        for kw in ({'exit_probability':.1},{'resource_planning_enabled':True},
                   {'state_capital_enabled':True},{'groups_per_society':2},
                   {'reproductive_enabled':False}):
            with self.assertRaises(ValueError):IntegratedConfig(**kw)

    def test_adapter_journal_rejects_missing_flow_not_balance_patch(self):
        ledger=AdapterLedger();token=ledger.begin({'a':4,'b':0})
        with self.assertRaisesRegex(RuntimeError,'unaccounted'):
            ledger.reconcile(token,{'a':3,'b':1},tick=1,phase='test')
        self.assertEqual(ledger.events,[])
        ledger.record(1,'a','b',1,'transfer')
        ledger.reconcile(token,{'a':3,'b':1},tick=1,phase='test')

    def test_actions_bound_to_announcing_incumbent(self):
        w=build_integrated_world()
        old=w.executives[0]
        w.set_actions([{'divert':True},{},{}])
        self.assertEqual(w.mechanism_actions[0]['divert_actor'],old)
        other=next(p.pid for p in w.living(group=0,adult=True) if p.pid!=old)
        w.societies[0]['controller']=other
        self.assertNotEqual(w.mechanism_actions[0]['divert_actor'],w.executives[0])

    def test_stale_audit_does_not_remove_successor(self):
        w=build_integrated_world();old=w.executives[0]
        successor=next(p.pid for p in w.living(group=0,adult=True) if p.pid!=old)
        w.pending_removals[0]=dict(pid=old,effective_tick=1)
        w.societies[0]['controller']=successor
        w._apply_authority_transitions(1)
        self.assertEqual(w.executives[0],successor)
        self.assertTrue(any(e['event']=='stale_audit_ignored' for e in w.mechanism_events))

    def test_removed_actor_cannot_immediately_fill_vacancy(self):
        w=build_integrated_world();old=w.executives[0]
        w.pending_removals[0]=dict(pid=old,effective_tick=1)
        w._apply_authority_transitions(1)
        w._choose_controller(0,force=True)
        self.assertNotEqual(w.executives[0],old)

    def test_financial_cash_not_private_gross(self):
        w=build_integrated_world(private_tax_per_adult=1,distribution_cash_limit=5)
        w.step()
        for row in w.mechanism_events:
            if row['event']=='cash_settlement':
                self.assertLessEqual(row['spent'],row['authorized_cash'])
                self.assertLessEqual(row['authorized_cash'],5)
                self.assertGreaterEqual(row['bank_after'],w.config.treasury_reserve)
        self.assertTrue(any(x['cause']=='explicit_private_tax' for x in w.adapter_ledger.events))

    def test_claim_franchise_tampering_rejected(self):
        w=build_integrated_world()
        keys=list(w.societies[0]['holdings'])
        w.societies[0]['holdings'][keys[0]]-=1
        w.societies[0]['holdings'][keys[1]]+=1
        with self.assertRaisesRegex(RuntimeError,'claim/franchise'):w.check()

    def test_unfunded_restriction_is_not_active(self):
        w=build_integrated_world(private_opening_finance=False)
        w.set_actions([{'restrict_exit':True},{},{}]);w.step()
        self.assertFalse(w.exit_barrier_active(0))

    def test_admission_does_not_credit_future_private_harvest(self):
        w=build_integrated_world()
        household=w.households(0)[0]
        quote=w.admission_quote(household,1)
        self.assertFalse(quote['accepted'])
        self.assertEqual(quote['reason'],'current_public_liquidity')
        self.assertEqual(w.societies[1]['bank'],0)

    def test_age_dead_people_retain_actual_meal_observation(self):
        w=build_integrated_world(maximum_age=5,initial_food=24,conflict_enabled=False,
            resistance_enabled=False,fertility_probability_low=0.,fertility_probability_high=0.,exit_enabled=False)
        reaching_limit=[p.pid for p in w.living() if p.age==4]
        self.assertTrue(reaching_limit)
        w.step()
        rows={r['pid']:r for r in w.observations}
        for pid in reaching_limit:
            self.assertFalse(w.people[pid].alive)
            self.assertEqual(rows[pid]['consumption'],2)

    def test_final_observations_include_real_movement_costs(self):
        w=build_integrated_world(initial_food=24,founders_per_group=10,maximum_age=18,
            group_capacity=32,private_tax_per_adult=4,distribution_cash_limit=12,status_threshold=100)
        before={pid:p.food for pid,p in w.people.items()};w.step()
        moves=[e for e in w.mechanism_events if e['event']=='migration_committed']
        self.assertTrue(moves)
        rows={r['pid']:r for r in w.observations}
        for pid,food in before.items():
            self.assertEqual(rows[pid]['stock_change'],w.people[pid].food-food)
            self.assertEqual(rows[pid]['scope'],'final_after_migration')
        self.assertTrue(all(r['scope']=='decision_before_migration'
            for r in w._migration_observation_snapshot if r['tick']==1))
        w.check()

    def test_fiscal_feedback_is_paid_and_has_declared_lag(self):
        w=build_integrated_world(initial_food=24,private_tax_per_adult=2,exit_enabled=False)
        w.step()
        opening=[r for r in w.integrated_fiscal_signals if r['cause']=='opening_governance_finance']
        taxes=[r for r in w.integrated_fiscal_signals if r['cause']=='explicit_private_tax']
        self.assertTrue(opening);self.assertTrue(taxes)
        self.assertTrue(all(r['paid_tick']==r['available_tick']==r['applied_tick']==1 for r in opening))
        self.assertTrue(all(r['available_tick']==2 and r['applied_tick'] is None for r in taxes))
        tax_paid=sum(e['amount'] for e in w.adapter_ledger.events if e['cause']=='explicit_private_tax')
        self.assertEqual(sum(r['burden'] for r in taxes),tax_paid)
        w.step()
        self.assertTrue(all(r['applied_tick']==2 for r in taxes))
        w.check()

    def test_unclassified_sink_cannot_hide_conserved_debit(self):
        w=build_integrated_world();w.people[0].food-=1;w.outflows['invented_sink']=1
        with self.assertRaisesRegex(RuntimeError,'unclassified'):w.check()

    def test_paid_private_build_then_owner_only_service(self):
        config=IntegratedConfig(conflict_enabled=False,resistance_enabled=False,initial_food=40,
            genetic_strength=1.,individual_stewardship_enabled=False,exit_enabled=False,
            fertility_probability_low=0.,fertility_probability_high=0.)
        tech=ResourceTechnology();recipes=dict(tech.recipes);recipes['build']=replace(recipes['build'],food=2)
        tech=replace(tech,recipes=recipes)
        def controller(world):
            if world.tick==1:
                return TickPlan(sites=(SitePlan(0,ResourcePlan((ResourceOrder('build',owner=0),)),
                    workers=(1,),food_sources=((0,2),),authorizers=(0,)),))
            equipment=world.resource_states[0].equipment[0]
            return TickPlan(sites=(SitePlan(0,ResourcePlan((ResourceOrder('operate',equipment_id=equipment.id),)),
                authorizers=(0,)),))
        w=IntegratedSocietyWorld(config=config,technology=tech,
            resource_states=[ResourceState(refined=1) for _ in range(3)],resource_controller=controller,
            initial_override={'gene':0,'culture':'D'})
        w.step();self.assertEqual(w.outflows['circular_process'],2)
        self.assertEqual(w.resource_states[0].equipment[0].owner,0)
        self.assertFalse(w.circular_bonus)
        self.assertNotIn(1,w._worked_this_tick)
        w.step();self.assertEqual(w.circular_bonus,{0:1})
        harvest=[e for e in w.reproductive_events if e['event']=='harvest' and e['tick']==2]
        self.assertEqual(next(e['request'] for e in harvest if e['pid']==0),config.defection_temptation+1)
        self.assertTrue(all(e['request']==config.defection_temptation for e in harvest if e['pid']!=0))
        w.check()

    def test_paid_public_reserve_and_individual_stewardship_are_distinct(self):
        w=IntegratedSocietyWorld(config=IntegratedConfig(conflict_enabled=False,resistance_enabled=False,
            initial_food=24,exit_enabled=False,individual_stewardship_enabled=False,
            reserve_enforcement_probability=1.,fertility_probability_low=0.,fertility_probability_high=0.),
            initial_override={'gene':1,'culture':'C'},reproductive_trait_override={'stewardship':0})
        w.set_actions([{'protect_resource':True},{},{}])
        w.step()
        # No initial public money: request alone cannot enforce anything.
        self.assertFalse(w.state_reserves[0])
        w.step()
        commitments=[e for e in w.mechanism_events if e['event']=='public_resource_reserve_committed']
        self.assertTrue(commitments)
        worker=commitments[-1]['worker']
        self.assertIn(worker,w.circular_reserved);self.assertNotIn(worker,w._worked_this_tick)
        self.assertTrue(any(e['event']=='reserve_enforcement' and e['enforced'] for e in w.reproductive_events))
        w.check()
        own=IntegratedSocietyWorld(config=replace(w.config,individual_stewardship_enabled=True),
            reproductive_trait_override={'stewardship':1})
        own.step()
        self.assertTrue(any(e['event']=='harvest' and e['reserve']>0 for e in own.reproductive_events))
        self.assertFalse(any(e['event']=='public_resource_reserve_committed' for e in own.mechanism_events))

    def test_audit_disqualified_actor_cannot_install_by_coalition(self):
        w=build_integrated_world();old=w.executives[0]
        for p in list(w.living(group=0)):
            if p.pid!=old:w._kill(p,'unit_control')
        w.pending_removals[0]=dict(pid=old,effective_tick=1);w._apply_authority_transitions(1)
        before=w.inventory()
        self.assertFalse(w._replacement(0,[old]))
        self.assertEqual(w.inventory(),before)
        self.assertIsNone(w.executives[0])
        self.assertEqual(w.resistance_events[-1]['reason'],'audit_disqualified_successor')


if __name__=='__main__':unittest.main()
