"""Pinned sources and small literal ledgers for one transfer deadline."""

from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from empirical.voucher_portability import legacy_transfer as p

ROOT = Path(__file__).resolve().parents[2]
GUIDE = Path(os.environ.get("PORTIN_TRANSFER_HUD_PDF", ROOT.parent / "source" / p.GUIDE["filename"]))
AUDIT = Path(os.environ.get("PORTIN_SANFORD_OIG_PDF", ROOT.parent / "source" / p.SANFORD["filename"]))
BASE = p.Deadline(0, 10, 20, 1, 10000, 0, 6000, 10000,
                  (p.CashReceipt("f", 8, "current_hap_funding", 8000),
                   p.CashReceipt("r", 10, "legacy_recovery", 2000)),
                  True)


def checked_text(path, source, first, last):
    raw = path.read_bytes()
    if (len(raw), sha256(raw).hexdigest()) != (source["bytes"], source["sha256"]):
        raise AssertionError("official PDF bytes differ from the pin")
    text = subprocess.run(["pdftotext", "-layout", "-f", str(first), "-l", str(last), str(path), "-"],
                          capture_output=True, text=True, check=True).stdout
    return re.sub(r"\s+", " ", text)


class PortInLegacyTransferTest(unittest.TestCase):
    def test_move_recovery_one_day_keeps_review_totals(self):
        on = p.diagnose(BASE)
        late = p.diagnose(BASE._replace(receipts=(BASE.receipts[0], BASE.receipts[1]._replace(usable_day=11))))
        self.assertEqual(on["through_review"], late["through_review"])
        self.assertEqual(on["through_review"]["legacy_claim_remainder_cents"], 4000)
        self.assertEqual((on["at_due"]["cash_gap_for_due_cents"], late["at_due"]["cash_gap_for_due_cents"]),
                         (0, 2000))
        self.assertEqual((on["at_due"]["legacy_claim_remainder_cents"], late["at_due"]["legacy_claim_remainder_cents"]),
                         (4000, 6000))

    def test_authority_alone_never_funds_due(self):
        for authority in (0, 300000, None):
            state = p.diagnose(BASE._replace(budget_authority_cents=authority))
            self.assertEqual(state["at_due"], p.diagnose(BASE)["at_due"])
        unknown = p.diagnose(BASE._replace(receipts=None))
        self.assertIsNone(unknown["at_due"])
        self.assertEqual(unknown["budget_authority_cents"], 10000)
        observed_empty = p.diagnose(BASE._replace(receipts=()))
        self.assertEqual(observed_empty["at_due"]["cash_gap_for_due_cents"], 10000)
        self.assertEqual(observed_empty["through_review"]["legacy_claim_remainder_cents"], 6000)

    def test_incomplete_or_unmatched_and_transfer_after_due_abstain(self):
        for override in ({"matched_closed_window": False}, {"units": None}, {"effective_day": None},
                         {"opening_legacy_claim_cents": None}, {"current_hap_due_cents": None},
                         {"spendable_at_transfer_cents": None}, {"effective_day": 11, "receipts": None}):
            state = p.diagnose(BASE._replace(**override))
            self.assertIsNone(state["at_due"])
            self.assertIsNone(state["through_review"])
        self.assertEqual(p.diagnose(BASE._replace(effective_day=11, receipts=None))["status"],
                         "transfer_after_deadline")

    def test_lineage_and_inconsistent_overcollection_guards(self):
        for override in ({"receipts": BASE.receipts + (BASE.receipts[0]._replace(source="legacy_recovery"),)},
                         {"receipts": (p.CashReceipt("r", 21, "legacy_recovery", 2000),)},
                         {"receipts": (p.CashReceipt("r", 10, "budget_authority", 2000),)},
                         {"receipts": (p.CashReceipt(" r", 10, "legacy_recovery", 2000),)},
                         {"receipts": (p.CashReceipt("r", 10, "legacy_recovery", 0),)},
                         {"effective_day": 9}, {"review_day": 9}, {"due_day": True},
                         {"units": 0}, {"matched_closed_window": 1}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                p.diagnose(BASE._replace(**override))
        state = p.diagnose(BASE._replace(opening_legacy_claim_cents=1999))
        self.assertEqual(state["status"], "legacy_recovery_exceeds_opening_claim")
        self.assertIsNone(state["at_due"])

    def test_literal_multi_day_ledger(self):
        for opening, debt, charge, current, recovery, fc_day, old_day in product(
                range(3), range(4), range(5), range(4), range(4), range(3), range(3)):
            observed = tuple(p.CashReceipt(*data) for data in
                             (("f", fc_day, "current_hap_funding", current),
                              ("r", old_day, "legacy_recovery", recovery)) if data[3])
            state = p.diagnose(p.Deadline(0, 1, 2, 1, 100, opening, debt, charge, observed, True))
            remaining = list(range(debt))
            cash, due = list(range(opening)), None
            if recovery > debt:
                self.assertIsNone(state["at_due"])
                continue
            for day in range(3):
                # Apply independent typed deposits, then read the same-day deadline.
                for receipt in observed:
                    if receipt.usable_day == day:
                        for _ in range(receipt.cents):
                            cash.append(None)
                            if receipt.source == "legacy_recovery":
                                remaining.pop()
                if day == 1:
                    due = (len(cash), len(remaining), len(list(range(charge))[len(cash):]))
            d = state["at_due"]
            self.assertEqual((d["cash_usable_for_due_cents"], d["legacy_claim_remainder_cents"],
                              d["cash_gap_for_due_cents"]), due)
            self.assertEqual(state["through_review"]["legacy_claim_remainder_cents"], len(remaining))

    def test_replay_exact_report(self):
        self.assertEqual(p.pretty(), (ROOT / "validation/portin_legacy_transfer/report.json").read_text())

    @unittest.skipUnless(GUIDE.is_file() and shutil.which("pdftotext"), "provide pinned HUD guide PDF and Poppler")
    def test_exact_hud_guide(self):
        s = checked_text(GUIDE, p.GUIDE, 27, 28)
        self.assertIn("Penalties for Failure to Pay the Receiving PHA in a Timely Manner", s)
        self.assertIn("indicating the number of units to be permanently transferred", s)
        self.assertIn("reduce the baseline number of units and budget authority from the initial PHA", s)
        self.assertIn("ceases with the transfer of the unit or units", s)
        self.assertIn("initial PHA continues to be responsible for any outstanding payments", s)

    @unittest.skipUnless(AUDIT.is_file() and shutil.which("pdftotext"), "provide pinned HUD OIG PDF and Poppler")
    def test_exact_historical_transfer_scope(self):
        s = checked_text(AUDIT, p.SANFORD, 14, 14)
        self.assertIn("With HUD’s approval, the board transferred its Section 8 portable voucher program", s)
        self.assertIn("to other housing agencies, effective January 1, 2011", s)
        history = p.source_summary()["historical_case"]
        self.assertIsNone(history["arrears_recovered_cents_from_this_transfer_finding"])
        self.assertIsNone(history["cash_available_at_due_date_cents"])


if __name__ == "__main__":
    unittest.main()
