import itertools
import json
import unittest
from pathlib import Path

from empirical.voucher_portability import liquidity


class RecurringVoucherLiquidityTest(unittest.TestCase):
    def test_matched_schedule(self):
        design = liquidity.report()
        fast, slow = (design[k] for k in ("immediate_after_each", "all_after_third"))
        for key, value in (("host_disbursement_cents", 265000),
                           ("origin_reimbursement_cents", 265000), ("settled_host_net_cents", 0)):
            self.assertEqual(fast[key], value)
            self.assertEqual(slow[key], value)
        self.assertEqual(fast["required_opening_host_headroom_cents"], 95000)
        self.assertEqual(slow["required_opening_host_headroom_cents"], 265000)
        self.assertIsNone(fast["first_infeasible_event_1_based"])
        self.assertEqual(slow["first_infeasible_event_1_based"], 2)

    def test_threshold_against_cash_walk(self):
        # Independent oracle: actually walk the host balance for each opening.
        # Enumerate every valid ordering of three payments and reimbursements.
        d, r = [("disburse", i) for i in range(3)], [("reimburse", i) for i in range(3)]
        orders = [p for p in itertools.permutations(d + r)
                  if [e for e in p if e[0] == "disburse"] == d
                  and all(p.index(d[i]) < p.index(r[i]) for i in range(3))]
        self.assertEqual(len(orders), 15)
        for amounts in itertools.product(range(1, 4), repeat=3):
            for order in orders:
                minimum = None
                for opening in range(sum(amounts) + 1):
                    cash, first = opening, None
                    for step, (kind, i) in enumerate(order, 1):
                        cash += amounts[i] if kind == "reimburse" else -amounts[i]
                        if cash < 0 and first is None:
                            first = step
                    if first is None and minimum is None:
                        minimum = opening
                    s = liquidity.replay(amounts, iter(order), opening)
                    self.assertEqual(s["first_infeasible_event_1_based"], first)
                    self.assertEqual(s["feasible_without_credit"], first is None)
                self.assertEqual(s["required_opening_host_headroom_cents"], minimum)
                self.assertEqual(cash, opening)
                self.assertLessEqual(max(amounts), minimum)
                self.assertLessEqual(minimum, sum(amounts))

    def test_malformed_or_unsettled(self):
        d, r = ("disburse", 0), ("reimburse", 0)
        for order in ([d], [r, d], [d, r, r], [d, d, r], [("x", 0)],
                      [("disburse", True)], [("disburse", -1)]):
            with self.subTest(order=order), self.assertRaises(ValueError):
                liquidity.replay([2], order, 3)
        for amounts, headroom in [([0], 0), ([True], 0), ([], -1), ([], True)]:
            with self.assertRaises(ValueError):
                liquidity.replay(amounts, [], headroom)
        self.assertTrue(liquidity.replay([], [], 0)["feasible_without_credit"])

    def test_pinned_report(self):
        path = Path(liquidity.__file__).with_name("liquidity_report.json")
        self.assertEqual(path.read_text(), json.dumps(liquidity.report(), indent=1, sort_keys=True) + "\n")
