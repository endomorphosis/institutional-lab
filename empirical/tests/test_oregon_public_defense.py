from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.oregon_public_defense import assay


MODULE = [sys.executable, "-m", "empirical.oregon_public_defense.assay"]
DATA = json.loads(assay.INPUT.read_bytes())


class OregonPublicDefenseTest(unittest.TestCase):
    def test_statewide_counts_ratios_and_not_listed_are_separate(self):
        r = assay.build()["releases"]
        for label, numbers in (
            ("july_2026", (9979, 2165, 451, 66, 385, 7814, 2172)),
            ("august_2026", (11259, 2296, 529, 83, 446, 8963, 2312)),
        ):
            row = r[label]["rows"]["statewide"]
            exits, dismissals, refiles, listed, complement, other, months = numbers
            self.assertEqual(row["table_1_displayed"]["total_exits"], exits)
            self.assertEqual(row["table_1_displayed"]["published_roberts_dismissals"], dismissals)
            self.assertEqual(row["table_2_displayed"]["refiles"], refiles)
            self.assertEqual(row["table_2_displayed"]["refiles_on_unrepresented_list_at_close"], listed)
            self.assertEqual(row["derived"]["refiles_not_on_list_at_close_complement"], complement)
            self.assertEqual(row["derived"]["other_list_exits_residual"], other)
            self.assertEqual(row["reconciliation"]["sum_monthly_dismissal_cells"], months)
            self.assertEqual(row["derived"]["dismissals_share_of_list_exits"], str(Fraction(dismissals, exits)))
            self.assertEqual(row["derived"]["listed_share_of_refiles_at_close"], str(Fraction(listed, refiles)))

    def test_county_and_vintage_residuals_not_treated_as_matched_flows(self):
        report = assay.build()
        for label, expected in (("july_2026", (6, 0, 1, 0, 0, 7)),
                                ("august_2026", (14, 0, 2, 0, 0, 16))):
            rows = report["releases"][label]["rows"]
            self.assertEqual(tuple(rows[key]["reconciliation"]["sum_monthly_cells_minus_published_dismissals"]
                                   for key in assay.COUNTIES), expected)
        totals = report["august_minus_july_published_snapshot_comparison"]["statewide"]
        self.assertEqual(totals["published_dismissal_total_change"], 131)
        self.assertEqual(totals["august_cell_as_reported_in_august_vintage"], 135)
        self.assertEqual(totals["august_cell_minus_published_total_change"], 4)
        self.assertEqual(totals["shared_displayed_month_cells_change"],
                         dict(zip(assay.MONTHS[:-1], (0, 0, 0, 0, 1, 4), strict=True)))
        self.assertEqual(totals["sum_monthly_cells_change"], 140)
        self.assertEqual(totals["change_in_month_cell_sum_minus_published_total_residual"], 9)
        self.assertEqual((totals["refiles_change"], totals["listed_refiles_at_close_change"],
                          totals["not_listed_refiles_at_close_change"]), (78, 17, 61))

    def test_exact_case_type_sum_keeps_printed_dash_separate_from_zero(self):
        report = assay.build()["releases"]
        for label, statewide in (
            ("july_2026", (157, 218, 68, 8)), ("august_2026", (186, 260, 75, 8)),
        ):
            release = report[label]
            rows = release["rows"]
            self.assertEqual(rows["statewide"]["table_2_displayed"]["refiles_by_type"],
                             dict(zip(assay.TYPES, statewide, strict=True)))
            self.assertIsNone(rows["multnomah"]["table_2_displayed"]["refiles_by_type"]["other"])
            self.assertEqual(rows["washington"]["table_2_displayed"]["refiles_on_unrepresented_list_at_close"], 0)
            self.assertEqual(rows["multnomah"]["reconciliation"]["refile_type_cells_printed_as_dash"], ["other"])
            self.assertEqual(release["sum_nonstatewide_rows_minus_published_statewide_by_column"]
                             ["table_2_numeric_type_cells"], dict.fromkeys(assay.TYPES, 0))

    def test_conditional_sharp_bound_exhaustive_and_empty(self):
        for n in range(7):
            for listed in range(n+1):
                allowed = {sum(mask) for mask in product((0, 1), repeat=n) if not any(mask[:listed])}
                low, high = assay.conditional_effective_bounds(n, listed)
                self.assertEqual(allowed, set(range(low, high+1)))
        with self.assertRaises(ValueError):
            assay.conditional_effective_bounds(1, 2)
        self.assertEqual(assay.conditional_effective_bounds(0, 0), [0, 0])
        self.assertIsNone(assay._share(0, 0))

    def test_reject_ledger_mismatch_and_wrong_total_with_original_source_not_repaired(self):
        for table, row, key, value, condition in (
            ("table_2", "jackson", "refiles_on_unrepresented_list_at_close", 61, "invalid case ledger"),
            ("table_2", "jackson", "published_roberts_dismissals", 321, "dismissal totals disagree"),
            ("table_2", "jackson", "refiles_by_type", dict(misdemeanor=44, c_felony=8, a_or_b_felony=5, other=0),
             "type cells"),
            ("table_1", "statewide", "total_exits", 9980, "county rows"),
        ):
            doc = deepcopy(DATA)
            doc["vintages"]["july_2026"][table][row][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, condition):
                assay.evaluate(doc)
        with self.assertRaisesRegex(ValueError, "in order"):
            assay.parse_tables("Table 2. Refiles\nTable 1. Exits\n", 6)

    def test_replay_input_and_publisher_file_integrity(self):
        expected = assay.INPUT.with_name("report.json")
        self.assertEqual(subprocess.check_output(MODULE), expected.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "tampered.json"
            path.write_bytes(assay.INPUT.read_bytes() + b"\n")
            with patch.object(assay, "INPUT", path), self.assertRaisesRegex(ValueError, "SHA256"):
                assay.build()
            for name in ("july.pdf", "august.pdf", "audit.pdf"):
                (Path(tmp) / name).write_bytes(b"not the original PDF")
            with self.assertRaisesRegex(ValueError, "publisher PDF byte mismatch"):
                assay.build(tmp)
            output = subprocess.run(MODULE + ["--output", str(path)], check=False, capture_output=True)
            self.assertNotEqual(output.returncode, 0)
            self.assertIn(b"refusing to overwrite", output.stderr)
