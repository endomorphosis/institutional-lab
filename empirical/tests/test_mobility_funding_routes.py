"""Cross-check a given move, separate claims, and the authority-side stop cases."""

from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from institutional_lab.mobility_funding_routes import Route, compare_route
from validation.mobility_funding_routes import assay

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = Path(os.environ.get("MOBILITY_FUNDING_SOURCE_DIR", ROOT.parent / "source"))


class MobilityFundingRoutesTest(unittest.TestCase):
    def test_matched_residence_owner_payment_do_not_identify_office(self):
        rows = list(assay.report()["synthetic_only"]["matched"].values())
        self.assertEqual([r["geographic_moves_given"] for r in rows], [1, 1, 1])
        self.assertEqual([r["owner_paid_by_due_cents"] for r in rows], [10000, 10000, 10000])
        self.assertEqual([r["hap_budget_source"] for r in rows], ["origin", "host", "origin"])
        self.assertEqual([r["voucher_administrator"] for r in rows], ["host", "host", "origin"])
        self.assertEqual([r["scheduled_owner_payor"] for r in rows], ["host", "host", "origin"])
        self.assertEqual([r["inspector_in_matched_case"] for r in rows], ["host", "host", "host"])
        self.assertEqual([r["interagency_hap_claim_cents"] for r in rows], [10000, 0, 0])
        self.assertEqual([r["origin_voucher_admin_accrual_before_labor_cents"] for r in rows], [4000, 0, 5000])

    def test_host_shortfall_routes_new_ordinary_case_not_move(self):
        s = assay.report()["synthetic_only"]
        self.assertEqual(s["confirmed_host_shortfall_ordinary"] | {"intended_route": "billing"}, s["matched"]["billing"])
        self.assertEqual(s["confirmed_host_shortfall_ordinary"]["intended_route"], "absorption")

    def test_late_valid_bill_is_not_discharged_by_host_payment(self):
        s = assay.report()["synthetic_only"]
        for k, gap in (("late_but_owner_paid", 0), ("late_and_owner_gap", 2000)):
            r = s[k]
            self.assertEqual(r["interagency_hap_open_at_due_cents"], 10000)
            self.assertEqual(r["owner_unpaid_at_due_cents"], gap)
            self.assertEqual(r["interagency_hap_received_by_due_cents"], 0)

    def test_aggregate_inspection_is_not_monthly_bill_or_cash(self):
        s = assay.report()["synthetic_only"]
        self.assertEqual(s["separate_inspection_reconciliation_control"],
                         s["matched"]["reciprocal"] | {"aggregate_inspection_due_from_origin_cents": 300})

    def test_small_penny_ledger(self):
        for due, origin, host, cap in product(range(1, 5), range(6), range(6), range(6)):
            # Route money through explicit addressable pockets, independently of min expressions.
            for route in Route:
                r = compare_route(route, **(assay.MATCHED | dict(hap_due=due, origin_ready=origin,
                                  host_ready=host, transfer_limit=cap, reciprocal_applies=route is Route.RECIPROCAL)))
                O, H, paid, received = list(range(origin)), list(range(host)), [], []
                permits = [None] * cap
                if route is Route.BILLING:
                    for _ in range(due):
                        if O and permits:
                            received.append(O.pop())
                            permits.pop()
                    H.extend(received)
                office = O if route is Route.RECIPROCAL else H
                for _ in range(due):
                    if office:
                        paid.append(office.pop())
                self.assertEqual(r["owner_paid_by_due_cents"], len(paid))
                self.assertEqual(r["interagency_hap_received_by_due_cents"], len(received))
                claim = due if route is Route.BILLING else 0
                self.assertEqual(r["interagency_hap_open_at_due_cents"], claim-len(received))

    def test_authority_and_amount_guards(self):
        for route, override in (
            (Route.RECIPROCAL, {}),
            (Route.RECIPROCAL, {"reciprocal_applies": True, "host_confirmed_shortfall": True}),
            (Route.BILLING, {"inspection_accrual": 1}),
            (Route.BILLING, {"host_ready": -1}),
            (Route.BILLING, {"transfer_limit": True}),
            (Route.ABSORPTION, {"hap_due": 0}),
            (Route.ABSORPTION, {"host_confirmed_shortfall": 1}),
            ("billing", {}),
        ):
            with self.subTest(route=route, override=override), self.assertRaises(ValueError):
                compare_route(route, **(assay.MATCHED | override))

    def test_report_and_evidence_labels(self):
        p = ROOT / "validation/mobility_funding_routes/report.json"
        self.assertEqual(assay.pretty(), p.read_text())
        s = assay.report()["source_scope"]
        self.assertIsNone(s["agreement_usage_or_current_case_applicability_observed"])
        self.assertIsNone(s["actual_owner_or_interagency_settlement_observed"])
        self.assertIsNone(s["shortfall_effect_on_reciprocal_contract_observed"])

    @unittest.skipUnless(all((SOURCE_DIR / assay.SOURCES[k]["filename"]).is_file()
                             for k in ("homeforward_plan", "hud_shortfall", "hud_billing"))
                         and shutil.which("pdftotext"), "provide the three pinned institutional PDFs and Poppler")
    def test_raw_authorities_and_explicit_scope(self):
        for key in ("homeforward_plan", "hud_shortfall", "hud_billing"):
            s = assay.SOURCES[key]
            p = SOURCE_DIR / s["filename"]
            data = p.read_bytes()
            self.assertEqual((len(data), sha256(data).hexdigest()), (s["bytes"], s["sha256"]))
        def read(key, page):
            p = SOURCE_DIR / assay.SOURCES[key]["filename"]
            result = subprocess.run(["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(p), "-"],
                                    capture_output=True, check=True, text=True)
            return re.sub(r"\s+", " ", result.stdout)
        # Pages 65–70 are scanned signed/resolution copies; verify exact PDF bytes,
        # plus the searchable introduction and its effective-date/issuer summary.
        plan = read("homeforward_plan", 48)
        self.assertIn("Effective July 1, 2012", plan)
        self.assertIn("while being served by the originating PHA", plan)
        shortfall = read("hud_shortfall", 48)
        self.assertIn("confirmed shortfall must continue to allow moves", shortfall)
        self.assertIn("must bill the initial PHA", shortfall)
        billing = read("hud_billing", 37)
        self.assertIn("may not terminate or delay making payments under existing billing", billing)


if __name__ == "__main__":
    unittest.main()
