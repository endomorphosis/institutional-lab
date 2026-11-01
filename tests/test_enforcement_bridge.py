"""Opt-in integration controls; scenario assumptions are not empirical fits."""
import json
from fractions import Fraction
import unittest
from institutional_lab.integrated_society import build_integrated_world


class EnforcementBridgeTests(unittest.TestCase):
    def world(self, **kwargs):
        w=build_integrated_world(seed=5,endogenous_enforcement=True,**kwargs)
        ids=[p.pid for p in w.living(group=0,adult=True)]
        ruler=w.executives[0];others=[p for p in ids if p!=ruler]
        # Food changes are matched with treasury transfers, not fabricated wealth.
        for pid in ids:
            amount=min(8,max(0,w.societies[0]['bank']))
            w.societies[0]['bank']-=amount;w.people[pid].food+=amount
        return w,ruler,others

    def pending(self,w,ruler):
        w.pending_removals[0]=dict(pid=ruler,effective_tick=w.tick)

    def run_round(self,w):
        token=w.adapter_ledger.begin(w._accounts());w._enforcement_round(0)
        w.adapter_ledger.reconcile(token,w._accounts(),tick=w.tick,phase='test_enforcement')
        w.check()

    def configure(self,w,others,**kwargs):
        args=dict(executor=others[0],successor=others[1],executor_force=3,ruler_force=1,
            operation_cost=1,seized_amount=0,enforce_value_after_harm=4,
            enforce_value_after_comply=-4,capture_value_after_harm=-5,capture_value_after_comply=-5)
        args.update(kwargs);w.configure_enforcement(0,**args)

    def test_detected_without_executor_keeps_actual_office_and_legal_dispute(self):
        w,r,others=self.world();self.pending(w,r)
        w._apply_authority_transitions(w.tick);self.run_round(w)
        self.assertEqual(w.executives[0],r)
        self.assertEqual(w.enforcement_states[0]['legal_removal_target'],r)
        self.assertIn(0,w.pending_removals)
        w._office_bans[(0,r)]=100;w._choose_controller(0,force=True)
        self.assertEqual(w.executives[0],r)

    def test_treasury_and_wealth_do_not_fund_executor_without_custody(self):
        w,r,o=self.world();self.configure(w,o,operation_cost=1000)
        self.pending(w,r);self.run_round(w)
        self.assertEqual(w.executives[0],r)
        self.assertEqual(w.mechanism_events[-1]['selected'],'stand_down')
        self.assertTrue(w.societies[0]['bank']>=0)

    def test_nominal_force_refuses_unprofitable_order_and_can_keep_paid_offer(self):
        w,r,o=self.world();self.configure(w,o,enforce_value_after_harm=-10,sponsor=o[1],prepaid_wage=1)
        self.pending(w,r);before=w.people[o[0]].food;self.run_round(w)
        self.assertEqual(w.executives[0],r)
        self.assertEqual(w.mechanism_events[-1]['selected'],'stand_down')
        self.assertEqual(w.people[o[0]].food,before+1)

    def test_success_legal_successor_and_later_capture(self):
        w,r,o=self.world();self.configure(w,o);self.pending(w,r);self.run_round(w)
        self.assertEqual(w.executives[0],o[1])
        self.assertEqual(w.enforcement_states[0]['dispute'],'enforced')
        self.assertEqual(w.enforcement_states[0]['legal_successor'],o[1])
        # Next political round: same legal nominee now governs; no automatic
        # loyalty persists and a changed incentive makes the executor seize office.
        w.tick+=1
        self.configure(w,o,successor=r,enforce_value_after_comply=0,
            capture_value_after_comply=4,executor_office_value=2)
        self.run_round(w)
        self.assertEqual(w.executives[0],o[0])
        self.assertEqual(w.enforcement_states[0]['dispute'],'captured')
        self.assertEqual(w.enforcement_states[0]['legal_successor'],o[1])
        w.tick+=1;self.run_round(w)
        self.assertEqual(w.executives[0],o[0])
        self.assertEqual(w.enforcement_states[0]['capture_count'],1)

    def test_zero_force_and_same_tick_replay_do_not_create_capacity(self):
        w,r,o=self.world();self.configure(w,o,executor_force=0,ruler_force=0)
        self.pending(w,r);self.run_round(w);before=w.inventory();n=len(w.mechanism_events)
        self.run_round(w)
        self.assertEqual(w.executives[0],r);self.assertEqual(w.inventory(),before)
        self.assertEqual(len(w.mechanism_events),n)

    def test_conflict_displaced_executor_cannot_supply_force_twice(self):
        w,r,o=self.world();self.configure(w,o);self.pending(w,r)
        w._displaced.add(o[0]);self.run_round(w)
        self.assertEqual(w.executives[0],r)

    def test_regime_label_does_not_change_physical_outcome(self):
        outcomes=[]
        for regime in ('hereditary','neo_monarchy','resident_vote'):
            w,r,o=self.world();w.societies[0]['regime']=regime
            self.configure(w,o);self.pending(w,r);self.run_round(w)
            outcomes.append((w.executives[0],w.mechanism_events[-1]['selected']))
        self.assertEqual(outcomes,[outcomes[0]]*3)

    def test_role_alias_rejected_and_all_history_ties_disclosed(self):
        w,r,o=self.world()
        with self.assertRaises(ValueError):self.configure(w,o,successor=o[0])
        self.configure(w,o,operation_cost=0,seized_amount=0,enforce_value_after_harm=0,
            enforce_value_after_comply=0,capture_value_after_harm=0,capture_value_after_comply=0)
        self.pending(w,r);self.run_round(w)
        event=w.mechanism_events[-1]
        self.assertEqual(event['best_responses'],['stand_down','execute_order','capture_office'])
        self.assertEqual(event['selected'],'stand_down')
        self.assertEqual(set(event['all_history_best_responses']),{'comply','harm'})

    def test_fractional_utilities_preserve_exact_game_and_json_reports(self):
        w,r,o=self.world()
        self.configure(w,o,enforce_value_after_harm=Fraction(3,2),
            enforce_value_after_comply=Fraction(-1,3),office_value=Fraction(7,4),
            executor_office_value=Fraction(1,8),capture_value_after_harm=Fraction(-3,2))
        self.assertEqual(w.enforcement_scenarios[0]['enforce_value_after_harm'],'3/2')
        json.dumps(w.enforcement_report());json.dumps(w.report())
        self.pending(w,r);self.run_round(w)
        self.assertEqual(w.mechanism_events[-1]['selected'],'execute_order')
        json.dumps(w.enforcement_report());json.dumps(w.report())

    def test_legacy_fine_and_resistance_bypasses_disabled(self):
        w,r,o=self.world();before=w.people[r].food
        w._executive_accountability(0)
        self.assertEqual(w.people[r].food,before)
        self.assertEqual(w._respond(0),[])
        self.assertIsNone(w._mobilize(0,o))
        self.assertFalse(w._replacement(0,o))
        w._copy_institutions();self.assertEqual(w.executives[0],r)

    def test_actual_diversion_generates_audit_without_automatic_removal(self):
        w=build_integrated_world(seed=0,endogenous_enforcement=True,
            conflict_enabled=False,private_tax_per_adult=2,treasury_reserve=0)
        old=w.executives[0]
        w.set_actions([{'divert':True} for _ in range(3)])
        w.step()
        self.assertTrue(any(e['event']=='executive_diversion' for e in w.mechanism_events))
        self.assertEqual(w.pending_removals[0]['pid'],old)
        w.step();w.check()
        self.assertEqual(w.executives[0],old)
        self.assertEqual(w.enforcement_states[0]['legal_removal_target'],old)
        self.assertEqual(w._office_bans,{})

    def test_actual_diversion_to_audit_to_funded_transfer_full_steps(self):
        w=build_integrated_world(seed=5,endogenous_enforcement=True,
            conflict_enabled=False,private_opening_finance=False,
            treasury_reserve=0,private_tax_per_adult=2)
        r=w.executives[0];o=[p.pid for p in w.living(group=0,adult=True) if p.pid!=r]
        for p in w.living(group=0,adult=True):
            if p.pid!=o[0]:p.food-=2;w.people[o[0]].food+=2
        self.configure(w,o);w.set_actions([{'divert':True},{},{}])
        self.assertEqual(w.pending_removals,{})
        for _ in range(4):w.step();w.check()
        self.assertTrue(any(e['event']=='executive_diversion' for e in w.mechanism_events))
        self.assertTrue(any(e['event']=='executive_enforcement' and e['observed_harm'] and e['successful'] for e in w.mechanism_events))
        self.assertEqual(w.executives[0],o[1])

    def test_actual_multitick_funding_failure_and_success(self):
        for funded in (False,True):
            w=build_integrated_world(seed=5,endogenous_enforcement=True,
                conflict_enabled=False,private_opening_finance=False)
            r=w.executives[0];o=[p.pid for p in w.living(group=0,adult=True) if p.pid!=r]
            if funded:
                # An explicitly declared initial funding transfer from existing
                # resident stocks, not money borrowed from future seizure.
                for p in w.living(group=0,adult=True):
                    if p.pid!=o[0]:p.food-=2;w.people[o[0]].food+=2
            self.configure(w,o)
            w.pending_removals[0]=dict(pid=r,effective_tick=1)
            for _ in range(4):
                w.step();w.check()
                self.assertEqual(w.executives[0],o[1] if funded else r)
                self.assertEqual(w.inventory()+sum(w.outflows.values()),w.initial_inventory+w.growth_total)
            self.assertEqual(w.enforcement_states[0]['dispute'],'enforced' if funded else 'unresolved')

    def test_enabled_full_steps_conserve_and_audit_tax_assumption(self):
        w=build_integrated_world(seed=5,endogenous_enforcement=True,private_tax_per_adult=1)
        for _ in range(4):w.step();w.check()
        self.assertEqual(w.inventory()+sum(w.outflows.values()),w.initial_inventory+w.growth_total)
        self.assertTrue(any(e['event']=='tax_collectability_assumption' for e in w.mechanism_events))
        self.assertIn('executive_enforcement',w.report())
        self.assertNotIn('executive_enforcement',build_integrated_world().report())

if __name__=='__main__':unittest.main()
