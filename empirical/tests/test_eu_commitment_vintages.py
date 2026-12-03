from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.eu_commitment_vintages import build_benchmark as assay


MODULE = [sys.executable, "-m", "empirical.eu_commitment_vintages.build_benchmark"]
TRANSCRIPTION = json.loads(assay.SOURCE.read_bytes())


class EuCommitmentVintageTest(unittest.TestCase):
    def test_real_case_and_inclusive_n_plus_two_boundary(self):
        self.assertEqual([assay.timing_screen(n, 2026) for n in (2022, 2023, 2024, 2025)],
                         ["beyond_n_plus_2", "beyond_n_plus_2",
                          "within_later_year_window", "within_later_year_window"])
        for n in (2018, 2022, 2024, 2027):
            self.assertEqual(assay.timing_screen(n, n-1), "not_a_later_budget_year")
            self.assertEqual(assay.timing_screen(n, n), "not_a_later_budget_year")
            self.assertEqual(assay.timing_screen(n, n+1), "within_later_year_window")
            self.assertEqual(assay.timing_screen(n, n+2), "within_later_year_window")
            self.assertEqual(assay.timing_screen(n, n+3), "beyond_n_plus_2")
        for value in (0, -1, 10000, True, 2026.0, "2026"):
            with self.assertRaises(ValueError):
                assay.timing_screen(2022, value)

    def test_vintages_have_distinct_amount_types_and_observed_outcomes(self):
        older, later = assay.build()["commitment_vintages"][:2], assay.build()["commitment_vintages"][2:]
        for row, n, amount in zip(older, (2022, 2023), (1044, 1078), strict=True):
            self.assertEqual(row["original_commitment_year"], n)
            self.assertEqual(row["observed_commitment_status"], "definitively_cancelled_by_outturn_year")
            source = row["annual_accounts_amount_at_published_million_scale"]
            self.assertEqual(source["cancelled_by_end_of_year"], n+2)
            self.assertEqual(source["total_reported_eur_million"], amount)
            self.assertEqual(source["of_which_ngeu_reported_eur_million"], 30)
            self.assertNotIn("transfer_amount_eur_current_prices", row)
        for row, n, amount in zip(later, (2024, 2025), (1079657748, 1121507024), strict=True):
            self.assertEqual(row["original_commitment_year"], n)
            self.assertEqual(row["observed_commitment_status"], "commission_mff_transfer_to_2026")
            self.assertEqual(row["transfer_amount_eur_current_prices"], amount)
            self.assertIsNone(row["ngeu_breakout_in_four_fund_transfer_table"])
            self.assertNotIn("annual_accounts_amount_at_published_million_scale", row)

    def test_exact_four_line_reconciliation(self):
        r = assay.build()["commission_transfer_reconciliation"]
        expected = {
            "05.03.01": (241903583, 251256764),
            "05.02.01": (775337620, 805677214),
            "09.03.01": (10644972, 10817278),
            "07.02.01": (51771573, 53755768),
        }
        self.assertEqual({line["budget_line"]: tuple(
            line["eur_by_original_commitment_year"][year] for year in ("2024", "2025")
        ) for line in r["lines_as_transcribed"]}, expected)
        self.assertEqual(r["published_and_recomputed_eur_by_original_commitment_year"],
                         dict(zip(("2024", "2025"), map(sum, zip(*expected.values())), strict=True)))
        self.assertEqual(r["published_and_recomputed_eur_combined"], 2201164772)
        self.assertEqual(r["price_basis"], "current_prices")

    def test_fixed_transfer_ledger_timing_sensitivity(self):
        rows = assay.build()["fixed_transfer_ledger_timing_sensitivity"]["rows"]
        self.assertEqual([(r["examined_budget_year"], r["eur_within_later_year_window"]) for r in rows],
                         [(2026, 2201164772), (2027, 1121507024), (2028, 0)])

    def test_reject_transfer_mismatch_missing_line_and_wrong_price_scale(self):
        for edit, error in (
            (lambda t: t["published_eur_totals_by_original_commitment_year"].__setitem__("2024", 1), "sum"),
            (lambda t: t["table_rows"].pop(), "missing fund line"),
            (lambda t: t["table_rows"].append(t["table_rows"][0]), "duplicate fund line"),
            (lambda t: t.__setitem__("price_basis", "2018_prices"), "price basis"),
            (lambda t: t.__setitem__("published_eur_combined_transfer", 2201164771), "combined transfer"),
            (lambda t: t.__setitem__("target_budget_year", 2027), "timing window"),
        ):
            doc = deepcopy(TRANSCRIPTION)
            edit(doc["observations"]["commission_transfer"])
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                assay.evaluate(doc)

    def test_distinct_council_dates_and_reject_ngeu_subset_mismatch(self):
        action = assay.build()["council_lift_chronology"]
        self.assertEqual([action[k] for k in ("adopted", "notified_and_effective", "official_journal_publication")],
                         ["2026-10-13", "2026-10-14", "2026-10-21"])
        doc = deepcopy(TRANSCRIPTION)
        doc["observations"]["council_lift"]["notified_and_effective"] = "2026-10-12"
        with self.assertRaisesRegex(ValueError, "chronology"):
            assay.evaluate(doc)
        doc = deepcopy(TRANSCRIPTION)
        doc["observations"]["annual_accounts_cancellations"][0]["of_which_ngeu_reported_eur_million"] = 1045
        with self.assertRaisesRegex(ValueError, "subset"):
            assay.evaluate(doc)

    def test_replay_cli_and_normalized_transcription_integrity(self):
        expected = assay.SOURCE.with_name("benchmark.json").read_bytes()
        self.assertEqual(subprocess.check_output(MODULE), expected)
        self.assertFalse(json.loads(expected)["source_provenance"]["all_raw_publisher_document_bytes_pinned"])
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "replica.json"
            bad.write_bytes(assay.SOURCE.read_bytes() + b"\n")
            with patch.object(assay, "SOURCE", bad), self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                assay.build()
            with self.assertRaisesRegex(ValueError, "official mirror PDF byte pin"):
                assay.build(bad)
        result = subprocess.run(MODULE + ["--output", str(assay.SOURCE)], capture_output=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"output aliases pinned input", result.stderr)
