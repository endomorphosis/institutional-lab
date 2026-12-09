"""Independent arithmetic, evidence boundaries, and pinned HUD source replay."""

from datetime import date
from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from empirical.voucher_portability import admin_fee as f

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get("PORTABILITY_ADMIN_FEE_PDF", ROOT.parent / "source" / f.HUD["filename"]))


def row(**overrides):
    fields = dict(billing="billed", hap_on_first=True, terms="default",
                  service_month=date(2026, 12, 1), through=date(2027, 1, 5),
                  assumed_processing_cents=3600)
    return f.unit_month(6059, 4205, 12, **(fields | overrides))


class PortabilityAdminFeeTest(unittest.TestCase):
    def test_exact_quote_against_scaled_integer_oracle(self):
        factors = {1: 88634, 2: 88634, 3: 88634, 4: 85634, 5: 85634, 6: 85634,
                   7: 85000, 8: 85000, 9: 85000, 10: 85000, 11: 85000, 12: 85000}
        rates = (0, 1, 4, 5, 3000, 4205, 5000, 6059, 8000, 79999)
        for origin, host, (month, p) in product(rates, rates, factors.items()):
            o, h = origin * 4, host * 5
            numerator = (o * p if o < h else h * p)
            integer, remainder = divmod(numerator, 500000)
            quote = f.default_quote(origin, host, month)
            self.assertEqual(quote["rounded_fee_cents"], integer + (remainder >= 250000))
            self.assertEqual(quote["binding_cap"], "host" if h < o else "origin" if o < h else "both")
            self.assertEqual(quote["marked_estimated_in_table"], month > 6)
        half_up = f.default_quote(100, 10, 7)
        self.assertEqual(half_up["unrounded_fee_cents"], "17/2")
        self.assertEqual(half_up["rounded_fee_cents"], 9)

    def test_hud_example_and_factor_labels(self):
        self.assertEqual(f.default_quote(6059, 4205, 12)["unrounded_fee_cents"], "14297/4")
        self.assertEqual([f.default_quote(6059, 4205, month)["rounded_fee_cents"]
                          for month in (1, 4, 12)], [3727, 3601, 3574])
        self.assertEqual(f.default_quote(3000, 4205, 12)["rounded_fee_cents"], 2040)
        self.assertEqual(f.default_quote(4205, 6059, 12)["rounded_fee_cents"], 2859)
        self.assertEqual(f.default_quote(5000, 4000, 12)["binding_cap"], "both")
        same_reference = row(service_month=date(2026, 4, 1))
        self.assertEqual(same_reference["reference_quote"]["factor_month"], 12)
        self.assertEqual(same_reference["default_fee_cents"], 3574)

    def test_identified_zero_without_overwriting_credit(self):
        for fields in ({"billing": "absorbed", "hap_on_first": None, "terms": "unknown"},
                       {"hap_on_first": False, "terms": "other"},
                       {"hap_on_first": False, "billing": "unknown"}):
            result = row(credit_cents=50, **fields)
            self.assertEqual(result["default_fee_cents"], 0)
            self.assertEqual(result["recorded_credit_cents"], 50)
            self.assertIsNone(result["isolated_fee_and_cost_lines"])

    def test_unknown_eligibility_and_alternative_terms_not_imputed(self):
        for fields in ({"billing": "unknown"}, {"hap_on_first": None},
                       {"terms": "unknown"}, {"terms": "other"}):
            self.assertIsNone(row(**fields)["default_fee_cents"])
        self.assertEqual(row(terms="other")["schedule_status"], "agreement_outside_default_formula")

    def test_schedule_credit_and_resource_expense_separated(self):
        unknown = row()
        self.assertEqual(unknown["default_fee_cents"], 3574)
        self.assertIsNone(unknown["recorded_credit_cents"])
        self.assertIsNone(unknown["isolated_fee_and_cost_lines"])
        for payment in (0, 1000, 3574, 3727, 5000):
            result = row(credit_cents=payment)
            self.assertEqual(result["default_fee_cents"], 3574)
            lines = result["isolated_fee_and_cost_lines"]
            self.assertEqual(lines["origin_fee_flow_cents"], -payment)
            self.assertEqual(lines["host_fee_less_assumed_cost_cents"], payment - 3600)
            self.assertEqual(lines["origin_fee_flow_cents"] + lines["host_fee_less_assumed_cost_cents"], -3600)
            self.assertEqual(lines["combined_cents"], -3600)
        projection = f.report()["synthetic_fixed_processing_costs"]["assume_full_default_settlement_by_cutoff"]
        self.assertEqual([x["isolated_fee_and_cost_lines"]["host_fee_less_assumed_cost_cents"]
                          for x in projection], [127, 1, -26])

    def test_rejects_bad_types_and_clock(self):
        for fields in ({"billing": "port-out"}, {"terms": "yes"}, {"hap_on_first": 1},
                       {"credit_cents": True}, {"credit_cents": -1}, {"assumed_processing_cents": 1.0},
                       {"service_month": date(2026, 12, 2)}, {"service_month": date(2025, 12, 1)},
                       {"through": date(2026, 11, 30)}, {"through": "2026-12-01"}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                row(**fields)
        for args in ((True, 20, 1), (10, -1, 2), (10, 20, 0), (10, 20, 13), (10, 20, 7.0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                f.default_quote(*args)

    def test_report_replays(self):
        self.assertEqual(f.pretty(), (ROOT / "validation/portability_admin_fee/report.json").read_text())

    @unittest.skipUnless(SOURCE.is_file() and shutil.which("pdftotext"), "provide pinned HUD PDF and Poppler")
    def test_pinned_pdf_transcription(self):
        raw = SOURCE.read_bytes()
        self.assertEqual(len(raw), f.HUD["bytes"])
        self.assertEqual(sha256(raw).hexdigest(), f.HUD["sha256"])
        pdf = subprocess.run(["pdftotext", "-layout", str(SOURCE), "-"],
                             capture_output=True, text=True, check=True).stdout
        p1, p2, *_ = pdf.split("\f")
        month_names = ("January February March April May June July August September October November December").split()
        parsed = re.findall(r"(Estimated )?(\w+) 2026,\s+at ([0-9.]+)%", p1)
        self.assertEqual([m for _, m, _ in parsed], month_names)
        pct = {"88.634": 88634, "85.634": 85634, "85": 85000}
        self.assertEqual([pct[v] for _, _, v in parsed], list(f.FACTOR))
        self.assertEqual([bool(mark) for mark, _, _ in parsed], [False] * 6 + [True] * 6)
        self.assertIn("apply the proration for billing purposes prospectively", re.sub(r"\s+", " ", p2))
        self.assertRegex(p2, r"\$42\.05 x 0\.85 = \$35\.74")


if __name__ == "__main__":
    unittest.main()
