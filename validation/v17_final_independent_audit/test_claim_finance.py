"""Independent synthetic unit fixtures only; no political or held-out worlds."""
import unittest
from copy import deepcopy
from fractions import Fraction as F
from types import SimpleNamespace as N
from institutional_lab.claims_finance import (ClaimSlot,ClaimBook,FinanceMixin,
    nearest_living_descendant,resident_value,owner_value,claim_slot_value,executive_value)

class Fixture(FinanceMixin):
    def __init__(self):
        self.people={i:N(pid=i,alive=True,group=0,society=0,age=10,parents=(),food=0) for i in range(6)}
        self.groups=[{'society':0}];self.societies=[{'bank':20}];self.config=N(maturity=4)
        self.mechanism_config=N(liquidity_reserve=4,audit_effective=True)
        self.mechanism_events=[];self.flows=[];self.tick=1;self.executives=[4];self.pending_removals={}
        self.operating_budgets=[16] # explicit pre-earned allowance in isolated finance unit
        self.mechanism_actions=[dict(rebate=2,divert=False)];self.initialize_claims([(0,1,2,3)])
    def living(self,group=None,adult=False):
        return [p for p in self.people.values() if p.alive and (group is None or p.group==group) and (not adult or p.age>=4)]
    def governance_funded(self,group):return True
    def households(self,group):return [(p.pid,) for p in self.living(group=group,adult=True)]
    def _mevent(self,event,**kwargs):self.mechanism_events.append(dict(event=event,tick=self.tick,**kwargs))
    def _pflow(self,pid,kind,credit=0,debit=0,**kwargs):self.flows.append(dict(pid=pid,kind=kind,amount=credit or debit,tick=self.tick,**kwargs))
    def _transfer_food(self,group,pid,amount,kind,**kwargs):
        self.societies[0]['bank']-=amount;self.people[pid].food+=amount
        self._pflow(pid,kind,credit=amount,group=group,**kwargs)
    def inventory(self):return self.societies[0]['bank']+sum(p.food for p in self.people.values())+sum(self.claim_escrow[0].values())

class ClaimsIndependentAudit(unittest.TestCase):
    def test_indivisible_blocks_retain_remainder_not_debt(self):
        b=ClaimBook(0,(ClaimSlot(0,F(1,3),0,0),ClaimSlot(1,F(2,3),1,1)))
        self.assertEqual(b.allocation(8),(6,{0:2,1:4},2))
        self.assertEqual(b.allocation(2),(0,{0:0,1:0},2))
    def test_succession_breadth_before_pid_and_nonlocal_eligible(self):
        p={0:N(pid=0,parents=(),alive=False),9:N(pid=9,parents=(0,99),alive=True),2:N(pid=2,parents=(8,99),alive=True),8:N(pid=8,parents=(0,99),alive=False)}
        self.assertEqual(nearest_living_descendant(p,0),9)
        p[9].alive=False;self.assertEqual(nearest_living_descendant(p,0),2)
        p[2].alive=False;self.assertIsNone(nearest_living_descendant(p,0))
    def test_settlement_escrow_once_not_bank_or_owner_receipt(self):
        w=Fixture();w.people[0].alive=False;initial=w.inventory();w._settle_residuals()
        self.assertEqual(w.inventory(),initial);self.assertEqual(w.claim_escrow[0][0],3)
        self.assertEqual(w.societies[0]['bank'],5)
        self.assertEqual(owner_value(w.flows,horizon=1),9)
        self.assertEqual(claim_slot_value(w.flows,0,0,horizon=1),0)
        before=deepcopy(vars(w))
        with self.assertRaises(RuntimeError):w._settle_residuals()
        self.assertEqual(vars(w),before)
        w.tick=2;w._settle_residuals();self.assertEqual(w.claim_escrow[0][0],3);self.assertEqual(w.inventory(),initial)
    def test_merged_heirs_do_not_merge_slots_and_escrow_releases_once(self):
        w=Fixture();w.people[0].alive=False;w.people[1].alive=False;w._settle_residuals()
        w.people[6]=N(pid=6,alive=True,group=7,society=7,age=0,parents=(0,1),food=0)
        total=w.inventory();budget=list(w.operating_budgets);w._update_claim_succession()
        self.assertEqual(w.operating_budgets,budget)
        self.assertEqual([s.beneficiary for s in w.claim_books[0].slots][:2],[6,6])
        self.assertEqual(w.people[6].food,6);self.assertEqual(w.inventory(),total)
        w._update_claim_succession();self.assertEqual(w.people[6].food,6)
        self.assertEqual(sum(s.fraction for s in w.claim_books[0].slots),1)
    def test_bank_capital_does_not_erase_signed_loss_or_authorize_payout(self):
        w=Fixture();w.operating_budgets=[-5];before=w.inventory();w._settle_residuals()
        self.assertEqual(w.operating_budgets,[-5]);self.assertEqual(w.societies[0]['bank'],20)
        self.assertEqual(w.inventory(),before);self.assertFalse(w.flows)

    def test_gross_slot_tie_conditional_net_cost_can_break(self):
        rows=[dict(tick=1,kind='dividend',pid=i,group=0,slot_id=i,amount=3) for i in range(4)]
        self.assertEqual(claim_slot_value(rows,0,0,horizon=1),owner_value(rows,horizon=1)/4)
        rows.append(dict(tick=1,kind='claimant_cost',pid=0,group=0,slot_id=0,amount=1))
        self.assertNotEqual(claim_slot_value(rows,0,0,horizon=1),owner_value(rows,horizon=1)/4)
    def test_consumption_and_terminal_stock_not_receipts_thrice(self):
        rows=[dict(tick=1,pid=0,kind=k,amount=a) for k,a in [('meal',2),('dividend',8),('executive_stipend',1),('executive_diversion',1)]]
        self.assertEqual(resident_value(rows,0,horizon=1,terminal_food=8,delta=1),4)
        self.assertEqual(resident_value(rows,0,horizon=1,terminal_food=8,terminal_alive=False,delta=1),2)
        self.assertEqual(owner_value(rows,horizon=1,delta=1),8)
        self.assertEqual(executive_value(rows,0,horizon=1,delta=1),2)

if __name__=='__main__':unittest.main()
