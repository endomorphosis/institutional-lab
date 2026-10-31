"""Exact neutral finance unit controls; no institutional branch or holdout runs."""
import unittest
from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from types import SimpleNamespace as NS
from institutional_lab.claims_finance import (ClaimSlot, ClaimBook, FinanceMixin,
    nearest_living_descendant, resident_value, owner_value, gross_owner_value, claim_slot_value, executive_value)


class FinancialWorld(FinanceMixin):
    """Real balances; already funded governance is an explicit unit-test premise."""
    def __init__(self, bank=16):
        self.tick=1;self.groups=[{'society':0}];self.societies=[{'bank':bank}]
        self.config=NS(maturity=4)
        self.people={i:NS(pid=i,group=0,society=0,food=0,age=10,alive=True,parents=()) for i in range(6)}
        self.mechanism_events=[];self.personal_flows=[]
        self.mechanism_config=NS(liquidity_reserve=4,audit_effective=True)
        self.mechanism_actions=[{'rebate':2,'divert':True}]
        self.executives=[0];self.pending_removals={};self.funded=True
        self.operating_budgets=[1000]
        self.initialize_claims()
    def living(self, group=None, adult=False):
        return [p for p in self.people.values() if p.alive and (group is None or p.group==group) and (not adult or p.age>=4)]
    def households(self, group):return [(p.pid,) for p in self.living(group=group,adult=True)]
    def governance_funded(self, group):return self.funded
    def _mevent(self,event,**fields):self.mechanism_events.append(dict(tick=self.tick,event=event,**fields))
    def _pflow(self,pid,kind,credit=0,debit=0,**meta):
        self.personal_flows.append(dict(tick=self.tick,pid=pid,kind=kind,credit=credit,debit=debit,**meta))
    def _transfer_food(self,group,pid,amount,kind,**meta):
        if type(amount) is not int or amount<0 or self.societies[group]['bank']<amount:raise ValueError('invalid transfer')
        if not self.people[pid].alive:raise ValueError('dead recipient')
        self.societies[group]['bank']-=amount;self.people[pid].food+=amount
        self._pflow(pid,kind,credit=amount,group=group,**meta)
        self._mevent(kind,group=group,pid=pid,amount=amount,**meta)
    def inventory(self):
        return sum(s['bank'] for s in self.societies)+sum(p.food for p in self.people.values())+sum(sum(s.values()) for s in self.claim_escrow)


class ClaimsFinanceTests(unittest.TestCase):
    def test_exact_fraction_blocks_and_immutable_identities(self):
        b=ClaimBook(0,(ClaimSlot(0,F(1,3),0,0),ClaimSlot(1,F(2,3),1,1)))
        self.assertEqual(b.allocation(8),(6,{0:2,1:4},2))
        with self.assertRaises(FrozenInstanceError):b.slots[0].slot_id=4
        for f in (0,-1,.25,True):
            with self.assertRaises(ValueError):ClaimSlot(0,f,0,0)
        with self.assertRaises(ValueError):ClaimBook(0,(ClaimSlot(0,F(1,4),0,0),))

    def test_real_transfers_reserve_and_next_tick_removal(self):
        w=FinancialWorld();before=w.inventory();w._settle_residuals();s=w.mechanism_events[-1]
        self.assertEqual((s['stipend'],s['diversion_paid'],s['rebate_paid'],s['dividend_block']),(1,1,2,8))
        self.assertEqual(w.societies[0]['bank'],4);self.assertEqual(w.inventory(),before)
        self.assertEqual(sum(p.food for p in w.people.values()),12)
        self.assertEqual(w.pending_removals,{0:{'pid':0,'effective_tick':2}})
        with self.assertRaises(RuntimeError):w._settle_residuals()
        self.assertEqual(w.inventory(),before)

    def test_remainder_is_retained_not_debt_or_income(self):
        w=FinancialWorld(8);w.mechanism_actions=[{'rebate':0,'divert':False}];w._settle_residuals()
        self.assertEqual(w.societies[0]['bank'],7)
        self.assertEqual(w.mechanism_events[-1]['rounding_remainder_retained'],3)
        self.assertFalse(w.mechanism_events[-1]['remainder_is_debt'])
        self.assertEqual(owner_value(w.mechanism_events,horizon=1),0)
        self.assertEqual(executive_value(w.mechanism_events,0,horizon=1),1)

    def test_insufficient_or_unfunded_service_cannot_pay(self):
        for bank,funded in ((3,True),(20,False)):
            w=FinancialWorld(bank);w.funded=funded;before=w.inventory();w._settle_residuals()
            self.assertEqual(w.inventory(),before);self.assertEqual(w.societies[0]['bank'],bank)
            self.assertEqual(sum(p.food for p in w.people.values()),0);self.assertEqual(w.pending_removals,{})

    def test_surplus_allowance_caps_cash_without_clipping_negative_balance(self):
        for budget in (0,-3):
            w=FinancialWorld(100);w.operating_budgets=[budget];w._settle_residuals()
            self.assertEqual(w.societies[0]['bank'],100)
            self.assertEqual(w.operating_budgets,[budget])
            self.assertEqual(w.mechanism_events[-1]['budget_allocated'],0)
        w=FinancialWorld(100);w.operating_budgets=[7];w._settle_residuals()
        self.assertEqual(w.operating_budgets,[3])
        self.assertEqual(w.societies[0]['bank'],96)
        self.assertEqual(w.mechanism_events[-1]['available_before'],7)
        self.assertEqual(w.mechanism_events[-1]['budget_allocated'],4)
        self.assertEqual(w.mechanism_events[-1]['budget_after'],3)

    def test_escrow_allocation_withdraws_allowance_but_release_does_not(self):
        w=FinancialWorld(13);w.operating_budgets=[9];w.people[0].alive=False
        w.executives=[4];w.mechanism_actions=[{'rebate':0,'divert':False}]
        w._settle_residuals()
        self.assertEqual(w.operating_budgets,[0])
        self.assertEqual(w.claim_escrow[0][0],2)
        self.assertEqual(w.mechanism_events[-1]['budget_allocated'],9)
        w.people[6]=NS(pid=6,group=0,society=0,food=0,age=0,alive=True,parents=(0,5))
        w.tick=2;w._update_claim_succession()
        self.assertEqual(w.people[6].food,2)
        self.assertEqual(w.operating_budgets,[0])

    def test_canonical_events_ignore_personal_flow_wrappers(self):
        rows=[dict(tick=1,event='personal_food_flow',kind='dividend',pid=0,credit=4,debit=0),
              dict(tick=1,event='dividend',pid=0,group=0,slot_id=0,amount=4),
              dict(tick=1,event='personal_food_flow',kind='meal',pid=0,credit=0,debit=2),
              dict(tick=1,event='consumption',pid=0,group=0,amount=2),
              # Event identity also takes priority over older funding subtype metadata.
              dict(tick=1,event='claimant_cost',kind='opening_industry',pid=0,group=0,amount=1,
                   claims=[{'group':0,'slot_id':0,'fraction':'1/4'}]),
              dict(tick=1,event='personal_food_flow',kind='executive_stipend',pid=0,credit=1,debit=0),
              dict(tick=1,event='executive_stipend',pid=0,group=0,amount=1)]
        self.assertEqual(gross_owner_value(rows,horizon=1),4)
        self.assertEqual(owner_value(rows,horizon=1),3)
        self.assertEqual(claim_slot_value(rows,0,0,horizon=1),3)
        self.assertEqual(resident_value(rows,0,horizon=1),2)
        self.assertEqual(executive_value(rows,0,horizon=1),1)
        self.assertEqual(owner_value([dict(tick=1,kind='dividend',pid=0,amount=4)],horizon=1),4)

    def test_unobserved_diversion_no_removal(self):
        w=FinancialWorld();w.mechanism_config.audit_effective=False;w._settle_residuals()
        self.assertEqual(w.pending_removals,{})
        self.assertFalse(next(e for e in w.mechanism_events if e['event']=='diversion_observation')['observed'])

    def test_invalid_action_is_preflighted(self):
        w=FinancialWorld();w.mechanism_actions[0]['rebate']=3;before=(w.inventory(),list(w.mechanism_events))
        with self.assertRaises(ValueError):w._settle_residuals()
        self.assertEqual((w.inventory(),w.mechanism_events),before)

    def test_dormant_slot_food_escrow_not_unrelated_fallback(self):
        w=FinancialWorld(13);w.people[0].alive=False;w.executives=[4]
        w.mechanism_actions=[{'rebate':0,'divert':False}];w._settle_residuals()
        self.assertIsNone(w.claim_books[0].slots[0].beneficiary)
        self.assertEqual(w.claim_escrow[0][0],2);self.assertEqual(w.societies[0]['bank'],4)
        self.assertEqual(w.inventory(),13);self.assertEqual(owner_value(w.mechanism_events,horizon=1),6)
        self.assertEqual(claim_slot_value(w.mechanism_events,0,0,horizon=1),0)
        w.people[6]=NS(pid=6,group=0,society=0,food=0,age=0,alive=True,parents=(0,5))
        w.tick=2;w._update_claim_succession()
        self.assertEqual(w.claim_books[0].slots[0].beneficiary,6)
        self.assertEqual(w.people[6].food,2);self.assertEqual(w.claim_escrow[0][0],0)
        self.assertEqual(w.inventory(),13);self.assertEqual(w.personal_flows[-1]['kind'],'claim_escrow_release')
        self.assertEqual(claim_slot_value(w.mechanism_events,0,0,horizon=2),F(19,10))

    def test_merged_heir_has_separate_slot_receipts(self):
        w=FinancialWorld(13);w.people[0].alive=w.people[1].alive=False
        w.people[6]=NS(pid=6,group=0,society=0,food=0,age=5,alive=True,parents=(0,1))
        w.executives=[4];w.mechanism_actions=[{'rebate':0,'divert':False}];w._settle_residuals()
        self.assertEqual([s.beneficiary for s in w.claim_books[0].slots],[6,6,2,3])
        self.assertEqual(w.people[6].food,4)
        self.assertEqual(claim_slot_value(w.mechanism_events,0,0,horizon=1),2)
        self.assertEqual(owner_value(w.mechanism_events,horizon=1,owner_ids=[6]),4)
        self.assertEqual(sum(s.fraction for s in w.claim_books[0].slots),1);self.assertEqual(w.inventory(),13)

    def test_generation_priority_then_pid_no_unrelated_fallback(self):
        w=FinancialWorld();w.people[0].alive=False;w.people[1].parents=(0,);w.people[1].alive=False
        w.people[2].parents=(0,);w.people[5].parents=(1,)
        self.assertEqual(nearest_living_descendant(w.people,0),2)
        w.people[2].alive=False;self.assertEqual(nearest_living_descendant(w.people,0),5)
        w.people[5].alive=False;self.assertIsNone(nearest_living_descendant(w.people,0))

    def test_departure_keeps_claim_cross_site_food_conserved(self):
        w=FinancialWorld(13);w.people[1].group=1;w.people[1].society=1
        w.mechanism_actions=[{'rebate':0,'divert':False}];w._settle_residuals()
        self.assertEqual(w.claim_books[0].slots[1].beneficiary,1)
        e=next(e for e in w.mechanism_events if e['event']=='dividend' and e['pid']==1)
        self.assertEqual((e['destination_group'],e['transfer_cost']),(1,0));self.assertEqual(w.inventory(),13)

    def test_escrow_or_fraction_tamper_rejected(self):
        w=FinancialWorld();w.claim_escrow[0][0]=1
        with self.assertRaises(RuntimeError):w.check_claims()
        w.claim_escrow[0][0]=0
        w.claim_books[0]=ClaimBook(0,(ClaimSlot(0,F(1,2),0,0),ClaimSlot(1,F(1,2),1,1)))
        with self.assertRaises(RuntimeError):w.check_claims()

    def test_consumption_terminal_stock_once_and_dead_zero(self):
        rows=[dict(tick=1,event='consumption',pid=4,amount=2),dict(tick=2,event='consumption',pid=4,amount=2),dict(tick=1,event='dividend',pid=4,amount=100)]
        self.assertEqual(resident_value(rows,4,horizon=2,terminal_food=8),F(2)+F(19,10)+F(361,200))
        self.assertEqual(resident_value(rows,4,horizon=2,terminal_food=8,stock_weight=0),F(39,10))
        self.assertEqual(resident_value(rows,4,horizon=2,terminal_food=8,terminal_alive=False),F(39,10))
        self.assertEqual(executive_value(rows,4,horizon=2),0)

    def test_gross_quarter_tie_but_net_unequal_financing_breaks_tie(self):
        rows=[dict(tick=1,event='dividend',group=0,slot_id=i,pid=i,amount=1) for i in range(4)]
        self.assertEqual(claim_slot_value(rows,0,0,horizon=1),owner_value(rows,horizon=1)/4)
        rows.append(dict(tick=1,event='claimant_cost',group=0,pid=0,amount=1,
            claims=[{'group':0,'slot_id':0,'fraction':'1/4'}],source='actual_private_opening_donation'))
        self.assertEqual(owner_value(rows,horizon=1),3);self.assertEqual(claim_slot_value(rows,0,0,horizon=1),0)
        self.assertNotEqual(claim_slot_value(rows,0,0,horizon=1),owner_value(rows,horizon=1)/4)

    def test_financing_attribution_stays_with_actual_target_issuer(self):
        rows=[dict(tick=1,event='claimant_cost',group=0,pid=6,amount=3,
            claims=[{'group':0,'slot_id':0,'fraction':'1/4'},
                    {'group':0,'slot_id':1,'fraction':'1/4'}])]
        self.assertEqual(owner_value(rows,horizon=1),-3)
        self.assertEqual(owner_value(rows,horizon=1,group=0),-3)
        self.assertEqual(owner_value(rows,horizon=1,group=1),0)
        self.assertEqual(claim_slot_value(rows,0,0,horizon=1),F(-3,2))
        self.assertEqual(claim_slot_value(rows,0,1,horizon=1),F(-3,2))
        self.assertEqual(claim_slot_value(rows,1,0,horizon=1),0)
        rows[0]['claims'].append({'group':1,'slot_id':0,'fraction':'1/4'})
        with self.assertRaises(ValueError):owner_value(rows,horizon=1)

    def test_gross_issuer_net_and_personal_expense_are_separate(self):
        rows=[dict(tick=1,event='dividend',group=0,slot_id=0,pid=6,amount=4),
              dict(tick=1,event='claimant_cost',group=0,pid=6,amount=1,
                   claims=[{'group':0,'slot_id':0,'fraction':'1/4'}]),
              dict(tick=1,event='movement_cost',group=0,pid=6,amount=1),
              dict(tick=1,event='consumption',group=0,pid=6,amount=2),
              # Actual donation to an issuer where this donor owns no claim is
              # still disclosed, but not charged to the donor's unrelated issuer.
              dict(tick=1,event='financing_contribution',group=1,pid=6,amount=2)]
        self.assertEqual(gross_owner_value(rows,horizon=1,group=0),4)
        self.assertEqual(owner_value(rows,horizon=1,group=0),3)
        self.assertEqual(owner_value(rows,horizon=1,group=1),0)
        self.assertEqual(claim_slot_value(rows,0,0,horizon=1),3)



if __name__=='__main__':unittest.main()
