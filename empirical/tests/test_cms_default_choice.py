import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from empirical.cms_default_choice import build_benchmark as benchmark


REPORT = Path(benchmark.__file__).with_name("benchmark.json")


def choice(returning, active, switched):
    return benchmark.Counts(returning, 0, returning, active, returning - active,
                            switched, active - switched)


def fixture_rows(year):
    """Synthetic full-width CSV layout, with separate printed totals and no raw data."""
    width = 102 if year == 2025 else 108
    header = [*benchmark.CSV_FIELDS,
              *(f"Ignored_{i}" for i in range(width - len(benchmark.CSV_FIELDS)))]
    if year == 2026:
        header[-1] = ""
    rows = [header]
    for state in sorted(benchmark.STATES):
        federal = state == "WA"
        row = [state, "HC.gov" if federal else "SBE", "10", "2", "8", "5", "3",
               "2" if federal else "NR", "3" if federal else "NR"]
        rows.append(row + [""] * (width - len(row)))
    for platform, n in (("HC.gov", 1), ("SBE", 50), ("All", 51)):
        row = ["Total", platform, str(10*n), str(2*n), str(8*n), str(5*n), str(3*n),
               "2" if platform == "HC.gov" else "NR",
               "3" if platform == "HC.gov" else "NR"]
        rows.append(row + [""] * (width - len(row)))
    if year == 2026:
        rows.extend([[""] * width for _ in range(4)])
    return rows


def encode(rows):
    handle = StringIO(newline="")
    csv.writer(handle).writerows(rows)
    return ("\ufeff" + handle.getvalue()).encode("utf-8")


class CMSDefaultChoiceTest(unittest.TestCase):
    def test_states_and_totals_are_distinct_sbe_nr_preserved(self):
        for year in (2025, 2026):
            with self.subTest(year=year):
                states, totals, trailing = benchmark.parse_csv(encode(fixture_rows(year)), year)
                self.assertEqual(len(states), 51)
                self.assertNotIn("Total", states)
                self.assertEqual(totals["HC.gov"], states["WA"][1])
                self.assertEqual(totals["All"].returning, 408)
                self.assertEqual(trailing, 4 if year == 2026 else 0)
                self.assertIsNone(states["OR"][1].active_off_crosswalk)
                self.assertIsNone(totals["SBE"].active_same_or_crosswalk)
                with self.assertRaisesRegex(ValueError, "unavailable"):
                    states["OR"][1].ratios()

    def test_invalid_count_identity_status_and_totals_fail_closed(self):
        for column, token, error in [
            (2, "11", "Cnsmr"), (5, "6", "Tot_Renrl"), (7, "4", "Actv_Renrl"),
            (7, "NR", "partial active"), (2, "1,1", "invalid CMS count"),
        ]:
            rows = fixture_rows(2025)
            next(row for row in rows if row[0] == "WA")[column] = token
            with self.subTest(column=column, token=token), self.assertRaisesRegex(ValueError, error):
                benchmark.parse_csv(encode(rows), 2025)
        rows = fixture_rows(2025)
        next(row for row in rows if row[0] == "OR")[7:9] = ["2", "3"]
        with self.assertRaisesRegex(ValueError, "availability"):
            benchmark.parse_csv(encode(rows), 2025)
        rows = fixture_rows(2025)
        next(row for row in rows if row[:2] == ["Total", "HC.gov"])[7:9] = ["3", "2"]
        with self.assertRaisesRegex(ValueError, "reconcile"):
            benchmark.parse_csv(encode(rows), 2025)

    def test_jurisdiction_schema_and_internal_empty_rows_refused(self):
        rows = fixture_rows(2026)
        rows[1][0] = "XX"
        with self.assertRaisesRegex(ValueError, "state/platform"):
            benchmark.parse_csv(encode(rows), 2026)
        rows = fixture_rows(2026)
        rows.insert(2, [""] * 108)
        with self.assertRaisesRegex(ValueError, "nontrailing"):
            benchmark.parse_csv(encode(rows), 2026)
        rows = fixture_rows(2026)
        rows[3][-1] = "fake unlabeled value"
        with self.assertRaisesRegex(ValueError, "unlabeled"):
            benchmark.parse_csv(encode(rows), 2026)

    def test_true_strict_reversal_and_tie(self):
        a, b, c = choice(100, 20, 16), choice(100, 80, 40), choice(100, 80, 64)
        self.assertGreater(a.ratios()[1], b.ratios()[1])
        self.assertLess(a.ratios()[2], b.ratios()[2])
        self.assertEqual(benchmark.rank_reversals({"A": a, "B": b, "C": c}), {
            "all_pairs": 3, "strict_reversals": 1, "same_direction": 1, "ties_in_either_measure": 1,
        })

    def test_decomposition_is_symmetric_exact_and_signed(self):
        old, new = choice(100, 20, 16), choice(100, 80, 40)
        result = benchmark.decompose(old, new)
        a = Fraction(result["activation_contribution"]["fraction"])
        q = Fraction(result["conditional_off_crosswalk_contribution"]["fraction"])
        m = Fraction(result["off_crosswalk_among_returning_change"]["fraction"])
        self.assertEqual((a, q, m), (Fraction(39, 100), Fraction(-15, 100), Fraction(24, 100)))
        self.assertEqual(m, a + q)
        backward = benchmark.decompose(new, old)
        for key, value in result.items():
            self.assertEqual(Fraction(value["fraction"]), -Fraction(backward[key]["fraction"]))

    def test_both_archive_and_payload_pins_guard_replay(self):
        year = 2025
        pin = benchmark.PINS[year]
        with TemporaryDirectory() as temp:
            archive = Path(temp) / "fake.zip"
            archive.write_bytes(b"x" * pin["zip_bytes"])
            with self.assertRaisesRegex(ValueError, "ZIP byte pin"):
                benchmark._load(archive, year)
            with ZipFile(archive, "w") as z:
                z.writestr(pin["csv_member"], b"x" * pin["csv_bytes"])
            raw = archive.read_bytes()
            temporary = {**pin, "zip_bytes": len(raw), "zip_sha256": sha256(raw).hexdigest()}
            with patch.dict(benchmark.PINS, {year: temporary}):
                with self.assertRaisesRegex(ValueError, "CSV byte pin"):
                    benchmark._load(archive, year)

    def test_retained_snapshot_counts_ranks_and_decomposition(self):
        result = json.loads(REPORT.read_text())
        self.assertEqual([result["release_checks"][y]["hc_gov_state_rows"] for y in ("2025", "2026")], [31, 30])
        self.assertEqual([result["release_checks"][y]["trailing_empty_rows"] for y in ("2025", "2026")], [0, 4])
        self.assertEqual(result["state_set"]["hc_gov_2025_only"], ["IL"])
        self.assertEqual(result["state_set"]["hc_gov_2026_only"], [])
        self.assertIsNone(result["platform_transition_counts"]["IL"]["2026"]["active_off_crosswalk"])
        self.assertEqual(result["release_checks"]["2025"]["printed_totals"]["HC.gov"]["returning"], 14287685)
        for year, target, reversals in [
            ("2025", (13932781, 7551744, 3837836), 142),
            ("2026", (13253780, 8262068, 5321996), 124),
        ]:
            row = result["matched_release"][year]
            counts = row["pool"]["counts"]
            self.assertEqual(tuple(counts[key] for key in ("returning", "active", "active_off_crosswalk")), target)
            self.assertEqual(len(row["states"]), 30)
            self.assertEqual(row["conditional_vs_marginal_rank_comparison"]["strict_reversals"], reversals)
            self.assertEqual(row["conditional_vs_marginal_rank_comparison"]["all_pairs"], 435)
        change = result["matched_pool_change"]
        self.assertEqual(Fraction(change["off_crosswalk_among_returning_change"]["fraction"]),
                         Fraction(change["activation_contribution"]["fraction"])
                         + Fraction(change["conditional_off_crosswalk_contribution"]["fraction"]))
