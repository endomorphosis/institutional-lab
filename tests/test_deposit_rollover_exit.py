import json
from pathlib import Path
import unittest

from institutional_lab.deposit_rollover_exit import evaluate
from validation.deposit_rollover_exit.assay import build


BASE = dict(opening_cash=250, old_deposit=700, old_deduction=100, new_deposit=700,
            moving_cost=50, rollover_limit=600, release_delay=2, offer_first=0,
            offer_last=0, daily_net=[0, 0, 0])


class DepositRolloverExitTests(unittest.TestCase):
    def test_cash_then_refund_cannot_finance_own_close(self):
        r = build()["panels"]["offer_expires_before_cash"]["policies"]
        self.assertEqual(r["cash_then_delayed_refund"]["maintained_move_days"], [])
        self.assertEqual(r["atomic_rollover"]["maintained_move_days"], [0, 1])
        self.assertEqual(r["atomic_rollover"]["trials"][0]["rows"][0]["cash"], 100)

    def test_budget_and_claims_reconcile_every_path_every_day(self):
        for case in build()["panels"].values():
            initial = case["inputs"]["opening_cash"]+case["inputs"]["old_deposit"]
            for path in [case["no_move"], *[t for p in case["policies"].values() for t in p["trials"]]]:
                resources = initial
                for row in path["rows"]:
                    resources += row["net_flow"]
                    self.assertEqual(resources, sum(row[k] for k in ("cash", "origin_escrow",
                        "refund_claim", "destination_escrow", "deduction_paid", "move_cost_paid")))

    def test_close_financed_is_not_maintained(self):
        case = build()["panels"]["rollover_close_then_shortfall"]
        t = case["policies"]["atomic_rollover"]["trials"][0]
        self.assertTrue(t["close_funded"])
        self.assertFalse(t["maintained_through_horizon"])
        self.assertEqual(t["first_unfunded_day"], 1)
        self.assertTrue(case["no_move"]["all_cash_obligations_covered"])

    def test_same_terminal_cash_can_hide_earlier_unfunded_balance(self):
        panels = build()["panels"]
        for label in ("both_funded_same_terminal_cash", "same_terminal_cash_hides_shortfall"):
            x, y = (p["trials"][0] for p in panels[label]["policies"].values())
            self.assertEqual(x["rows"][-1]["cash"], y["rows"][-1]["cash"])
            self.assertEqual(x["maintained_through_horizon"], label.startswith("both"))
            self.assertTrue(y["maintained_through_horizon"])

    def test_scheduled_receipt_stays_a_claim_past_horizon(self):
        t = build()["panels"]["partial_transfer_holds_residual"]["policies"]["atomic_rollover"]["trials"][0]
        self.assertEqual(t["rollover"], 500)
        self.assertEqual(t["rows"][-1]["cash"], 0)
        self.assertEqual(t["rows"][-1]["refund_claim"], 100)
        self.assertTrue(t["maintained_through_horizon"])

    def test_zero_limit_identity_and_bounded_destination(self):
        r = evaluate(**(BASE | {"rollover_limit": 0}))["policies"]
        self.assertEqual(r["atomic_rollover"], r["cash_then_delayed_refund"])
        r = evaluate(**(BASE | {"new_deposit": 1, "rollover_limit": 2000}))["policies"]
        self.assertEqual(r["atomic_rollover"]["eligible_transfer_on_close"], 1)

    def test_fail_closed_invalid_inputs(self):
        for invalid in ({"old_deduction": 701}, {"daily_net": [0, 0.5]}, {"offer_last": 3},
                        {"release_delay": 0}, {"moving_cost": -1}, {"rollover_limit": True}):
            with self.assertRaises(ValueError):
                evaluate(**(BASE | invalid))

    def test_report_replays_byte_for_byte(self):
        path = Path("validation/deposit_rollover_exit/report.json")
        self.assertEqual(path.read_text(), json.dumps(build(), indent=2, sort_keys=True)+"\n")
