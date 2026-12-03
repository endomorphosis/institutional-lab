import json
from pathlib import Path
import unittest

from institutional_lab.review_deadline import Ledger, POLICIES, REVIEW_RESULTS, Terms, replay, report


class ReviewDeadlineTest(unittest.TestCase):
    def test_four_boundary_fixtures_keep_collateral_tradeoff_visible(self):
        # (posted, service accessed) under stay, full, protected.
        cases = {
            4: ((0, False), (4, False), (0, False)),
            5: ((0, True), (4, False), (0, True)),
            8: ((0, True), (4, False), (3, True)),
            9: ((0, True), (4, True), (4, True)),
        }
        for b, expected in cases.items():
            terms = Terms(b, 5, 9, 4)
            for review in REVIEW_RESULTS:
                with self.subTest(b=b, review=review):
                    rows = [replay(terms, policy, review) for policy in POLICIES]
                    self.assertEqual(tuple((r["placed_hold"], r["service_at_deadline"]) for r in rows), expected)
                    self.assertTrue(all(r["same_flag_assumed"] for r in rows))
                    self.assertEqual(rows[1]["incremental_service_loss_from_hold"], b in (5, 8))
                    self.assertFalse(rows[2]["incremental_service_loss_from_hold"])
                    self.assertTrue(all(r["initial_cash_insufficient_without_hold"] == (b == 4) for r in rows))

    def test_late_invoice_cure_does_not_restore_service(self):
        row = replay(Terms(8, 5, 9, 4), "full_hold", "cleared_inability")
        self.assertFalse(row["service_at_deadline"])
        self.assertEqual((row["timely_invoice_payment"], row["late_invoice_payment"]), (0, 5))
        self.assertEqual(row["ledger_endpoints"]["after_service_cutoff"]["invoice_paid"], 0)
        self.assertEqual(row["ledger_endpoints"]["after_invoice_cure_before_review"]["invoice_paid"], 5)
        self.assertEqual(row["final_liquid_cash"], 12)
        self.assertEqual(row["deposit_released"], 4)
        self.assertEqual(row["final_penalty"], 0)

    def test_partially_funded_full_hold_is_not_reported_as_full_collateral(self):
        terms = Terms(2, 5, 9, 4)
        row = replay(terms, "full_hold", "substantiated_refusal")
        self.assertEqual((row["placed_hold"], row["short_of_maximum_hold"]), (2, 2))
        self.assertEqual((row["deposit_applied_to_penalty"], row["penalty_paid_from_liquid_at_review"]), (2, 2))
        self.assertEqual(row["final_liquid_cash"], 2)
        self.assertFalse(row["incremental_service_loss_from_hold"])

    def test_exhaustive_cash_conservation_at_each_stage(self):
        for b in range(8):
            for d in range(6):
                for h in range(6):
                    y = max(0, d+h-b)
                    terms = Terms(b, d, y, h)
                    for case in REVIEW_RESULTS:
                        ending = b+y-d-(h if case == "substantiated_refusal" else 0)
                        for policy in POLICIES:
                            out = replay(terms, policy, case)
                            self.assertEqual(out["final_liquid_cash"], ending)
                            self.assertEqual(out["timely_invoice_payment"] + out["late_invoice_payment"], d)
                            self.assertEqual(out["deposit_applied_to_penalty"] + out["deposit_released"], out["placed_hold"])
                            self.assertEqual(out["deposit_applied_to_penalty"] + out["penalty_paid_from_liquid_at_review"],
                                             out["final_penalty"])
                            for state in out["ledger_endpoints"].values():
                                self.assertEqual(sum(state[k] for k in ("liquid", "held", "invoice_paid", "penalty_remitted")),
                                                 b + state["inflow_received"])

    def test_unsupported_funding_and_cash_inputs_fail_closed(self):
        for inputs in ((4, 5, 0, 4), (True, 1, 1, 1), (4, -5, 9, 4), (4, 5, 9.0, 4)):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                Terms(*inputs)
        with self.assertRaisesRegex(ValueError, "unknown provisional policy"):
            replay(Terms(4, 5, 9, 4), "invent_cash", "cleared_inability")
        with self.assertRaisesRegex(ValueError, "unknown adjudication result"):
            replay(Terms(4, 5, 9, 4), "stay", "presumed_refusal")
        with self.assertRaisesRegex(ValueError, "cash conservation"):
            Ledger(liquid=10).verify(3)

    def test_retained_report_replay(self):
        path = Path(__file__).resolve().parents[1] / "validation/review_deadline/report.json"
        self.assertEqual(path.read_text(encoding="utf-8"), json.dumps(report(), indent=2, sort_keys=True) + "\n")
