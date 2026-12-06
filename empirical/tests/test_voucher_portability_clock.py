"""Source-backed, synthetic tests for the portability observation clock."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from validation.voucher_portability_clock import fixture as f

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT.parent / "source"
BASE = f.Case(60, 45, 50, 90)
TIMELY = replace(BASE, filing=f.Receipt(85, 85))
APPROVED = replace(TIMELY, decision=f.Decision(f.Receipt(105, 107), "approved"))


class VoucherPortabilityClockTest(unittest.TestCase):
    def test_unreached_through_expiry_is_not_observed_expiry(self):
        self.assertEqual(f.observe(BASE, 49)["status"], "not_yet_issued")
        self.assertEqual(f.observe(BASE, 90, 90)["status"], "search_open_no_recorded_filing")
        self.assertEqual(f.observe(BASE, 95, 89)["status"], "filing_evidence_incomplete")
        self.assertEqual(f.observe(BASE, 95, 90)["status"], "no_timely_filing")
        filed_at_close = replace(BASE, filing=f.Receipt(90, 90))
        self.assertEqual(f.observe(filed_at_close, 90, 90)["status"], "timely_filing_no_visible_notice")
        self.assertEqual(f.observe(filed_at_close, 95, 95)["remaining_search_days"], 0)
        late = replace(BASE, filing=f.Receipt(92, 92))
        self.assertEqual(f.observe(late, 92, 92)["status"], "late_first_filing")

    def test_notice_clock_and_payer_gates(self):
        self.assertIsNone(f.observe(APPROVED, 106, 106)["written_notice_on"])
        self.assertEqual(f.observe(APPROVED, 106, 106), f.observe(TIMELY, 106, 106))
        approval = f.observe(APPROVED, 107, 107)
        self.assertEqual(approval["status"], "written_approval_no_visible_hap")
        self.assertEqual(approval["toll_days"], 20)
        self.assertEqual(approval["resumed_expiry"], 110)
        for payer in ("absorbed", "billed"):
            for execution in (108, 112):
                case = replace(APPROVED, contract=f.Contract(110, f.Receipt(execution, execution+2), payer))
                for cutoff in range(105, 118):
                    row = f.observe(case, cutoff, cutoff)
                    self.assertEqual(row["status"] == "hap_effective_and_visible",
                                     cutoff >= max(110, execution+2))
                    if cutoff < execution+2:
                        self.assertIsNone(row["contract"])
                    else:
                        self.assertEqual(row["contract"]["payer"], payer)
        effective_later = replace(APPROVED, contract=f.Contract(110, f.Receipt(108, 108), "billed"))
        self.assertEqual(f.observe(effective_later, 108)["status"], "hap_visible_not_yet_effective")

    def test_denial_resumes_exact_balance_including_both_boundaries(self):
        for submitted in (50, 85, 90):
            for decided in (submitted, 105, 112):
                case = replace(BASE, filing=f.Receipt(submitted, submitted),
                               decision=f.Decision(f.Receipt(decided, decided), "denied"))
                resume = f.observe(case, decided)
                self.assertEqual(resume["toll_days"], decided-submitted)
                self.assertEqual(resume["remaining_search_days"], 90-submitted)
                expiry = 90 + decided - submitted
                self.assertEqual(f.observe(case, expiry)["status"], "written_denial_search_open")
                self.assertEqual(f.observe(case, expiry+1)["status"], "written_denial_search_expired")
        self.assertEqual(f.guide_denial_example(), (68, 68))

    def test_out_of_scope_or_unrealizable_chronology_rejected(self):
        cases = (
            replace(BASE, baseline_expiry=89),
            replace(BASE, arrived=61, issued=62),
            replace(BASE, filing=f.Receipt(50, 49)),
            replace(APPROVED, filing=f.Receipt(92, 92)),
            replace(APPROVED, decision=f.Decision(f.Receipt(84, 90), "denied")),
            replace(APPROVED, contract=f.Contract(110, f.Receipt(171, 171), "billed")),
            replace(TIMELY, contract=f.Contract(110, f.Receipt(110, 110), "billed")),
        )
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                f.observe(case, 60)
        lagged = replace(BASE, filing=f.Receipt(85, 95))
        self.assertEqual(f.observe(lagged, 91, 84)["status"], "filing_evidence_incomplete")
        with self.assertRaisesRegex(ValueError, "completeness contradicts"):
            f.observe(lagged, 91, 90)
        with self.assertRaisesRegex(ValueError, "future"):
            f.observe(BASE, 90, 91)

    def test_retained_report_replays(self):
        self.assertEqual((ROOT / "validation/voucher_portability_clock/report.json").read_text(), f.pretty())

    @unittest.skipUnless(shutil.which("pdftotext") and all(
        (SOURCE / x["filename"]).is_file() for x in (f.GUIDE, f.FORM)),
        "provide both pinned HUD PDFs in ../source and Poppler pdftotext")
    def test_pinned_sources_and_printed_example(self):
        observed = []
        for x, page in ((f.GUIDE, "21"), (f.FORM, "2")):
            path = SOURCE / x["filename"]
            raw = path.read_bytes()
            self.assertEqual(len(raw), x["bytes"])
            self.assertEqual(sha256(raw).hexdigest(), x["sha256"])
            rendered = subprocess.run(["pdftotext", "-f", page, "-l", page, "-layout", str(path), "-"],
                                      capture_output=True, text=True, check=True).stdout
            observed.append(re.sub(r"\s+", " ", rendered))
        guide, form = observed
        for phrase in ("Voucher Expiration Date: June 29", "Tenancy Approval: May 15",
                       "PHA Denies Unit: May 24", "New Voucher Expiration Date: July 8"):
            self.assertIn(phrase, guide)
        for phrase in ("failed to submit a request for tenancy approval",
                       "absorbing the family into our own program effective",
                       "We executed a HAP contract on", "billing your agency", "HUD-52665 (10/2026)"):
            self.assertIn(phrase, form)


if __name__ == "__main__":
    unittest.main()
