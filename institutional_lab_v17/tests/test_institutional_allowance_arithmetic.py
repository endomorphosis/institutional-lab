"""Exact v17 arithmetic bridges; no population stepping or assay run."""
from fractions import Fraction as F
from types import SimpleNamespace, MethodType
import unittest
from institutional_lab.claims_finance import owner_value, claim_slot_value
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld as World


def receipts(dividend, cost=0):
    rows = []
    for tick in (1, 2):
        for slot in range(4):
            rows.append(dict(tick=tick, event='dividend', group=0, slot_id=slot,
                             pid=slot, amount=dividend))
            if cost:
                rows.append(dict(tick=tick, event='claimant_cost', group=0,
                                 slot_id=slot, pid=slot, amount=cost))
    return rows


class InstitutionalAllowanceArithmeticTests(unittest.TestCase):
    def test_actual_receipt_helpers_preserve_conditional_quarter_order(self):
        branches = [receipts(2, 3), receipts(1, 0), receipts(3, 2)]
        values = []
        for rows in branches:
            aggregate = owner_value(rows, group=0, horizon=2)
            slot = claim_slot_value(rows, 0, 0, horizon=2)
            self.assertEqual(aggregate, 4*slot)
            self.assertIsInstance(slot, F)
            values.append((aggregate, slot))
        for a, sa in values:
            for b, sb in values:
                self.assertEqual(a <= b, sa <= sb)
                self.assertEqual(a == b, sa == sb)

    def test_nominal_quarter_does_not_guarantee_order_with_unequal_costs(self):
        a = receipts(2)[:4]  # four actual first-tick dividends, total8
        a.append(dict(tick=1,event='claimant_cost',group=0,slot_id=0,pid=0,amount=3))
        b = receipts(1)[:4]
        self.assertGreater(owner_value(a,group=0,horizon=1), owner_value(b,group=0,horizon=1))
        self.assertLess(claim_slot_value(a,0,0,horizon=1), claim_slot_value(b,0,0,horizon=1))
        # Nominal allocation or dormant escrow is not a paid receipt.
        dormant = [dict(tick=1,event='claim_escrow_commitment',group=0,slot_id=0,amount=2)]
        self.assertEqual(claim_slot_value(dormant,0,0,horizon=1), 0)

    def test_signed_telescoping_and_escrow_debit_once(self):
        # (net harvest, physical consumption, discretionary commitments, late movement)
        rows = [(59,56,3,2), (59,56,0,0), (59,56,1,0)]
        allowance = 0
        totals = [0,0,0,0]
        balances = []
        for row in rows:
            allowance += row[0]-row[1]-row[2]-row[3]
            totals = [x+y for x,y in zip(totals,row)]
            self.assertEqual(allowance,totals[0]-totals[1]-totals[2]-totals[3])
            balances.append(allowance)
        self.assertEqual(balances,[-2,1,3])
        bank, personal, escrow = 10, 2, 0
        bank,personal,escrow = bank-3,personal+1,escrow+2
        self.assertEqual(bank+personal+escrow,12)
        before_allowance=allowance
        personal,escrow=personal+2,escrow-2
        self.assertEqual(bank+personal+escrow,12)
        self.assertEqual(allowance,before_allowance)  # release not another commitment
        # Clipping the first deficit would yield3 rather than1 at tick2.
        self.assertNotEqual(max(0,balances[0])+3, balances[1])

    def test_actual_late_migration_debit_remains_negative(self):
        probe=SimpleNamespace(tick=1,operating_budgets=[1,0,0],
                              mechanism_events=[],_personal_flows=[])
        probe._mevent=MethodType(World._mevent,probe)
        World._pflow(probe,0,'migration_cost',debit=3,origin=0,destination=1)
        self.assertEqual(probe.operating_budgets,[-2,0,0])
        costs=[e for e in probe.mechanism_events if e['event']=='resource_surplus_cost']
        self.assertEqual(len(costs),1)
        self.assertEqual(costs[0]['budget_after'],-2)
        self.assertEqual(costs[0]['amount'],3)


if __name__=='__main__': unittest.main()
