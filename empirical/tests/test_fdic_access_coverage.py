import hashlib
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest

from empirical.fdic_access_coverage import replay
from institutional_lab.fdic_access_coverage import CoveredBalance, Mass, bound_at, complete_at


class CoverageTests(unittest.TestCase):
    def test_population_and_extremes(self):
        rows = replay.POPULATION
        bounds = bound_at(1, rows)
        self.assertEqual(bounds.total, Mass(105, 5_000_000))
        self.assertEqual(bounds.observed_late, Mass(1, 1_000_000))
        self.assertEqual(bounds.unknown, Mass(4, 3_000_000))
        self.assertEqual(bounds.lower, Mass(100, 1_000_000))
        self.assertEqual(bounds.upper, Mass(104, 4_000_000))
        self.assertEqual(complete_at(1, rows, ()), bounds.lower)
        self.assertEqual(complete_at(1, rows, (x.subject for x in replay.UNKNOWN)), bounds.upper)

    def test_cutoff_inclusive_and_missing_not_late(self):
        data = [CoveredBalance("a", 9, 0), CoveredBalance("b", 20, None), CoveredBalance("c", 2, 1)]
        early = bound_at(0, data)
        self.assertEqual(early.lower, Mass(1, 9))
        self.assertEqual(early.observed_late, Mass(1, 2))
        one = bound_at(1, data)
        self.assertEqual(one.lower, Mass(2, 11))
        self.assertEqual(one.observed_late, Mass(0, 0))
        self.assertEqual(one.unknown, early.unknown)
        self.assertEqual(one.upper, Mass(3, 31))

    def test_joint_support_and_ranking_reversal(self):
        data = replay.report()["hypothetical_only"]
        expected = {(100 + sum(mask), 1_000_000 + sum(a for a, yes in
            zip((200_000, 300_000, 500_000, 2_000_000), mask) if yes))
            for mask in product((False, True), repeat=4)}
        self.assertEqual({(x["people"], x["cents"]) for x in data["joint_support"]}, expected)
        self.assertNotIn((100, 4_000_000), expected)
        self.assertEqual(data["ranking_reversal"]["three_smaller_unknowns_timely"],
                         {"people": 103, "cents": 2_000_000})
        self.assertEqual(data["ranking_reversal"]["only_largest_unknown_timely"],
                         {"people": 101, "cents": 3_000_000})

    def test_known_rows_cannot_be_reclassified(self):
        rows = [CoveredBalance("early", 2, 0), CoveredBalance("late", 3, 7),
                CoveredBalance("unknown", 4, None)]
        for label in ("early", "late", "nonexistent"):
            with self.subTest(label=label), self.assertRaises(ValueError):
                complete_at(0, rows, (label,))
        self.assertEqual(complete_at(0, rows, ("unknown",)), Mass(2, 6))

    def test_deduplicate_and_validate_input(self):
        for args in (("", 1, None), ("a", 0, None), ("a", -1, None), ("a", True, None),
                     ("a", 1, -1), ("a", 1, 0.1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                CoveredBalance(*args)
        with self.assertRaises(ValueError):
            bound_at(0, [])
        with self.assertRaises(ValueError):
            bound_at(-1, [CoveredBalance("x", 1, None)])
        with self.assertRaises(ValueError):
            bound_at(0, [CoveredBalance("x", 1, None), CoveredBalance("x", 2, 0)])

    def test_documentary_reports_do_not_fill_individual_data(self):
        raw = replay.report()
        obs = raw["documentary_observations"]
        self.assertEqual(obs["agency_2009"]["financial_institutions_failed"], 140)
        self.assertEqual(obs["agency_2009"]["reported_within_business_days"], 1)
        self.assertIsNone(obs["agency_2009"]["recipient_level_record"])
        self.assertEqual(obs["plan_2025"]["first_access_business_day_targets"], {"friday": 1, "other_day": 2})
        self.assertIsNone(obs["plan_2025"]["unconfirmed_records_exposure_count"])
        self.assertIsNone(obs["plan_2025"]["unconfirmed_records_exposure_balance"])
        self.assertEqual(json.dumps(raw, indent=2, sort_keys=True) + "\n",
                         (replay.HERE / "report.json").read_text())

    @unittest.skipUnless(os.environ.get("FDIC_ACCESS_2009_PDF"), "optional original FDIC annual report")
    def test_optional_2009_annual_report_bytes_and_scope(self):
        source = replay.HERE / "sources.json"
        ref = json.loads(source.read_text())["fdic_2009_report"]
        path = Path(os.environ["FDIC_ACCESS_2009_PDF"])
        raw = path.read_bytes()
        self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (ref["bytes"], ref["sha256"]))
        command = shutil.which("pdftotext")
        self.assertIsNotNone(command)
        extracts = {}
        for page in ref["physical_pages"]:
            text = subprocess.check_output([command, "-raw", "-f", str(page), "-l", str(page), path, "-"],
                                           text=True).lower()
            extracts[page] = " ".join(text.split())
        self.assertIn("140 financial institutions failed", extracts[47])
        self.assertIn("insured funds available to all depositors", extracts[47])
        self.assertIn("one business day of the failure", extracts[47])
        self.assertIn("friday", extracts[62])
        self.assertIn("two business days", extracts[62])
        self.assertGreaterEqual(extracts[62].split("2 identify", 1)[0].count("achieved."), 4)
