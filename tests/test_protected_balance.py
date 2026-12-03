from datetime import date, datetime
import json
from pathlib import Path
import unittest

from institutional_lab.protected_balance import Deposit, amounts, lookback, report, review_account


class ProtectedBalanceTest(unittest.TestCase):
    def test_calendar_day_clamp_precedes_normalization_of_month(self):
        for review, earliest, latest in (
            (date(2025, 9, 1), date(2025, 6, 30), date(2025, 8, 31)),
            (date(2025, 5, 1), date(2025, 2, 28), date(2025, 4, 30)),
            (date(2024, 5, 1), date(2024, 2, 29), date(2024, 4, 30)),
            (date(2025, 2, 1), date(2024, 11, 30), date(2025, 1, 31)),
            (date(2025, 3, 17), date(2025, 1, 16), date(2025, 3, 16)),
        ):
            self.assertEqual(lookback(review), (earliest, latest))

    def test_book_date_endpoints_and_co_owner_not_filtered(self):
        r = review_account(
            order_id="first", review_date=date(2025, 12, 2), balance_cents=160,
            deposits=(
                Deposit(date(2025, 9, 30), 500),
                Deposit(date(2025, 10, 1), 30, beneficiary="target"),
                Deposit(date(2025, 10, 1), 40, beneficiary="co_owner"),
                Deposit(date(2025, 11, 1), 1000, qualifying=False),
                Deposit(date(2025, 12, 1), 50, beneficiary="target"),
                Deposit(date(2025, 12, 2), 60),
            ),
        )
        self.assertEqual(r["qualifying_in_window_cents"], 120)
        self.assertEqual(r["balance_at_review_cents"], 160)
        self.assertEqual(r["protected_cents"], 120)
        self.assertEqual(r["arithmetic_excess_cents"], 40)
        self.assertTrue(r["appendix_a_account_holder_notice_required"])

    def test_routing_no_fabricated_monetary_outputs_or_continuing_action(self):
        cases = report()["section_path_and_boundary_controls"]
        b = cases["qualified_attached_appendix_b"]
        self.assertFalse(b["part_212_account_review_performed"])
        self.assertEqual(b["route"], "customary_qualified_attached_appendix_b")
        self.assertIsNone(b["appendix_a_account_holder_notice_required"])
        no_deposits = cases["no_qualifying_in_window_deposit"]
        self.assertTrue(no_deposits["part_212_account_review_performed"])
        self.assertEqual(no_deposits["qualifying_in_window_cents"], 0)
        self.assertFalse(no_deposits["appendix_a_account_holder_notice_required"])
        same = cases["same_order_served_again_after_review"]
        self.assertFalse(same["part_212_account_review_performed"])
        self.assertEqual(same["route"], "no_new_review_or_action_same_order")
        for r in (b, no_deposits, same):
            self.assertIsNone(r["protected_cents"])
            self.assertIsNone(r["arithmetic_excess_cents"])
        new = cases["new_order_fresh_review_of_same_account"]
        self.assertTrue(new["part_212_account_review_performed"])
        self.assertEqual(new["qualifying_in_window_cents"], 1200)
        self.assertEqual(new["arithmetic_excess_cents"], 1800)

    def test_all_appendix_examples_and_intraday_balance_context(self):
        result = report()
        self.assertEqual(len(result["appendix_c_lookback_examples"]), 4)
        cases = result["appendix_c_protected_amount_examples"]
        self.assertEqual(len(cases), 5)
        self.assertEqual([
            (row["result"]["protected_cents"], row["result"]["arithmetic_excess_cents"],
             row["result"]["appendix_a_account_holder_notice_required"]) for row in cases
        ], [(100000, 0, False), (450000, 50000, True), (300000, 200000, True),
            (200000, 100000, True), (700000, 0, False)])
        self.assertEqual(cases[2]["opening_balance_cents"] - cases[2]["withdrawal_before_review_cents"],
                         cases[2]["result"]["balance_at_review_cents"])
        self.assertEqual(cases[3]["review_day_deposit_included_in_review_balance_cents"], 100000)
        self.assertGreater(cases[4]["result"]["protected_cents"], cases[4]["order_face_amount_context_only_cents"])
        self.assertNotIn("reported_deposits", cases[4])

    def test_zero_balance_amount_bound_and_type_guards(self):
        for balance in range(12):
            for eligible in range(1, 12):
                r = amounts(balance, eligible)
                self.assertEqual(r["protected_cents"], min(balance, eligible))
                self.assertEqual(r["protected_cents"] + r["arithmetic_excess_cents"], balance)
                self.assertEqual(r["appendix_a_account_holder_notice_required"], balance > eligible)
        with self.assertRaises(ValueError):
            amounts(-1, 5)
        with self.assertRaises(ValueError):
            amounts(6, 0)
        with self.assertRaises(ValueError):
            lookback(datetime(2025, 12, 1))
        with self.assertRaises(ValueError):
            Deposit(date(2025, 12, 1), True)
        with self.assertRaises(ValueError):
            review_account(order_id="first", reviewed_order_ids="first")
        with self.assertRaises(ValueError):
            review_account(order_id="first", qualified_attached_appendix_b=1)

    def test_retained_report_byte_reproduction(self):
        path = Path(__file__).resolve().parents[1] / "validation/protected_balance/report.json"
        self.assertEqual(json.dumps(report(), indent=2, sort_keys=True) + "\n",
                         path.read_text(encoding="utf-8"))
