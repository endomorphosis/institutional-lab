"""Checks of publication-level accounting, not cross-year case linkage."""

from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from empirical.sec_enforcement_ledger import benchmark as b


class SecEnforcementLedgerTest(unittest.TestCase):
    def test_pinned_report_replay(self):
        report = Path("validation/sec_enforcement_ledger/report.json")
        self.assertEqual(json.dumps(b.replay(), indent=2, sort_keys=True) + "\n", report.read_text())

    def test_funding_and_rank_reverse(self):
        years = b.replay()["years"]
        f = years["2026"]
        self.assertEqual(f["current_collections_short_of_disbursements"], 662619)
        self.assertEqual(f["current_collections_short_of_outward_uses"], 857969)
        self.assertEqual(f["opening_treasury_plus_current_collections_short_of_outward_uses"], 345118)
        self.assertEqual(Fraction(f["disbursements_over_current_collections"]), Fraction(900040, 237421))
        rates = [Fraction(years[y]["note6_total_net_over_gross"]) for y in ("2024", "2025", "2026")]
        self.assertGreater(rates[0], rates[2])
        self.assertGreater(rates[2], rates[1])
        self.assertGreater(years["2025"]["note16_current_year"]["closing_net_receivable"],
                           f["note16_current_year"]["closing_net_receivable"])
        self.assertEqual(f["opening_minus_prior_printed_close"], {
            "treasury": 0, "other_cash": -1, "investments": 1, "net_receivable": 1
        })

    def test_rejects_flow_row_change_not_paid_by_existing_stock(self):
        raw = json.loads(b.ROWS.read_text())
        raw["2026"]["note16_columns"]["2026"]["collections"] += 1
        with self.assertRaisesRegex(ValueError, "Treasury flow"):
            b.summarize(raw)

    def test_rejects_balanced_but_mismatched_comparator(self):
        raw = json.loads(b.ROWS.read_text())
        restatement = raw["2026"]["note16_columns"]["2025"]
        restatement["collections"] += 1
        restatement["disbursements_signed"] -= 1
        with self.assertRaisesRegex(ValueError, "comparator"):
            b.summarize(raw)

    def test_rejects_invalid_tier_ledger(self):
        raw = json.loads(b.ROWS.read_text())
        raw["2024"]["note6_tiers_and_total"][0][1] += 1
        with self.assertRaisesRegex(ValueError, "gross/allowance/net"):
            b.summarize(raw)

    def test_amount_parser_signed_and_decimal_rejection(self):
        self.assertEqual(b._take_amounts("Disbursements   (900,040)   (136,473)", "Disbursements", 2),
                         [-900040, -136473])
        for bad in ("(900,040", "900,04", "900.040", "—"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                b._take_amounts(f"Disbursements   {bad}", "Disbursements", 1)

    def test_rejects_wrong_pinned_input_before_parsing(self):
        manifest = json.loads(b.SOURCES.read_text())
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / manifest[0]["filename"]).write_bytes(b"not the SEC PDF")
            with self.assertRaisesRegex(ValueError, "pinned SEC PDF bytes changed"):
                b.replay(d)
