"""Exact source replay and independent finite receipt-splitting checks."""

from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from empirical.voucher_portability import receipt_posting as p

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get("PORTIN_SANFORD_OIG_PDF", ROOT.parent / "source" / p.SANFORD["filename"]))
BASE = p.Window((p.Receipt("r1", 6000, "focal_only"), p.Receipt("r2", 9000, "either")),
                0, 0, 10000, 15000, True, True)


class ReceiptPostingTest(unittest.TestCase):
    def test_audit_receipt_floor_is_not_a_closed_pool(self):
        observed = p.source_summary()
        self.assertEqual(observed["identified_unposted_received_dollars_strictly_greater_than"], 39000)
        self.assertEqual(observed["postings_of_identified_deposits_dollars"],
                         {"general_ledger": 0, "subsidiary_receivable_ledger": 0})
        self.assertIsNone(observed["same_cohort_denominator_dollars"])
        self.assertIsNone(observed["focal_attributable_cents_bounds"])
        self.assertIn("not administrative fees", observed["program"])

    def test_fixed_cash_and_postings_different_focal_bounds(self):
        restricted = p.diagnose(BASE)
        flexible = p.diagnose(BASE._replace(receipts=(BASE.receipts[0]._replace(eligible="either"), BASE.receipts[1])))
        for field in ("cleared_received_cents", "general_ledger_posted_cents", "subsidiary_ledger_posted_cents"):
            self.assertEqual(restricted[field], flexible[field])
        self.assertEqual(restricted["focal_attributable_cents_bounds"], [6000, 10000])
        self.assertEqual(flexible["focal_attributable_cents_bounds"], [0, 10000])

    def test_book_entries_do_not_clear_cash_or_match_a_claim(self):
        baseline = p.diagnose(BASE)
        for gl, subsidiary in product((0, 15000, None), repeat=2):
            after = p.diagnose(BASE._replace(gl_posted_cents=gl, subsidiary_posted_cents=subsidiary))
            self.assertEqual(after["cleared_received_cents"], 15000)
            self.assertEqual(after["focal_attributable_cents_bounds"], baseline["focal_attributable_cents_bounds"])
        books_only = p.diagnose(BASE._replace(receipts=None, gl_posted_cents=15000, subsidiary_posted_cents=15000))
        self.assertIsNone(books_only["cleared_received_cents"])
        self.assertIsNone(books_only["focal_attributable_cents_bounds"])

    def test_literal_multi_deposit_allocations(self):
        for amounts in ((1,), (2, 1), (3, 2, 1), (2, 3, 2, 1)):
            for kinds in product(p.ELIGIBILITY, repeat=len(amounts)):
                receipts = tuple(p.Receipt(str(i), x, k) for i, (x, k) in enumerate(zip(amounts, kinds, strict=True)))
                options = [(r.cents,) if r.eligible == "focal_only" else (0,) if r.eligible == "other_only"
                           else range(r.cents + 1) for r in receipts]
                possible = {sum(x) for x in product(*options)}
                for a, b in product(range(sum(amounts) + 1), repeat=2):
                    literal = {x for x in possible if x <= a and sum(amounts) - x <= b}
                    result = p.diagnose(p.Window(receipts, None, None, a, b, True, True))
                    if literal:
                        self.assertEqual(result["status"], "conditional_focal_bounds")
                        lo, hi = result["focal_attributable_cents_bounds"]
                        self.assertEqual(set(range(lo, hi + 1)), literal)
                    else:
                        self.assertEqual(result["status"], "inconsistent_closed_allocation")
                        self.assertIsNone(result["focal_attributable_cents_bounds"])

    def test_known_empty_distinct_from_unknown_and_open_scope(self):
        empty = p.diagnose(BASE._replace(receipts=(), focal_unpaid_cents=0, other_unpaid_cents=0))
        self.assertEqual(empty["cleared_received_cents"], 0)
        self.assertEqual(empty["focal_attributable_cents_bounds"], [0, 0])
        for overrides in ({"other_unpaid_cents": None}, {"same_cutoff_and_scope": False},
                          {"closed_divisible_allocation": False},
                          {"receipts": (BASE.receipts[0]._replace(eligible=None), BASE.receipts[1])}):
            state = p.diagnose(BASE._replace(**overrides))
            self.assertEqual(state["cleared_received_cents"], 15000)
            self.assertIsNone(state["focal_attributable_cents_bounds"])

    def test_duplicate_and_invalid_values_rejected(self):
        for overrides in ({"receipts": BASE.receipts + (BASE.receipts[0],)}, {"receipts": ""},
                          {"receipts": (p.Receipt(" r1", 1, "either"),)},
                          {"receipts": (p.Receipt("r", 0, "either"),)},
                          {"receipts": (p.Receipt("r", 1, "unknown-as-string"),)},
                          {"gl_posted_cents": True}, {"subsidiary_posted_cents": -1},
                          {"same_cutoff_and_scope": 1}, {"closed_divisible_allocation": None}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                p.diagnose(BASE._replace(**overrides))

    def test_report_replays(self):
        self.assertEqual(p.pretty(), (ROOT / "validation/portin_receipt_posting/report.json").read_text())

    @unittest.skipUnless(SOURCE.is_file() and shutil.which("pdftotext"), "provide pinned HUD OIG PDF and Poppler")
    def test_exact_primary_pdf(self):
        raw = SOURCE.read_bytes()
        self.assertEqual((len(raw), sha256(raw).hexdigest()), (p.SANFORD["bytes"], p.SANFORD["sha256"]))
        cover = subprocess.run(["pdftotext", "-layout", "-f", "1", "-l", "1", str(SOURCE), "-"],
                               capture_output=True, text=True, check=True).stdout
        self.assertIn("October 28, 2011", cover)
        self.assertIn("2012-AT-1002", cover)
        pages = subprocess.run(["pdftotext", "-layout", "-f", "13", "-l", "14", str(SOURCE), "-"],
                               capture_output=True, text=True, check=True).stdout.split("\f")
        page13, page14 = (re.sub(r"\s+", " ", s) for s in pages[:2])
        for evidence in (r"months December 2009 through March 2010",
                         r"more than \$17,000 in housing assistance payments that the Authority made to landlords",
                         r"more than \$39,000 in direct deposit payments that the Authority received",
                         r"not posted to the general ledger or recorded in its subsidiary accounts receivable ledger"):
            self.assertRegex(page13, evidence)
        self.assertIn("We did not determine whether any of the conditions discussed above contributed", page14)
        self.assertIn("program to other housing agencies, effective January 1, 2011", page14)


if __name__ == "__main__":
    unittest.main()
