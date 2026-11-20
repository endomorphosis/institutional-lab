from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.succession.ruler_records import ROOT, counts, evaluate, load_extract, read_source


class HistoricalRulerRecordsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_extract()

    def test_versioned_assay_and_fixed_horizon_counts(self):
        report = json.loads(json.dumps(evaluate(self.rows), default=str))
        self.assertEqual(report, json.loads((ROOT / "report.json").read_text()))
        self.assertEqual((report["reign_records"], report["polities"]), (723, 27))
        self.assertEqual(report["terminal_coding_overlap"], {"both": 88, "authors_only": 98, "dow_only": 1})
        self.assertEqual(report["primogeniture_changes_within_observed_reign"], 17)
        self.assertEqual(len({(r.polity, r.reign) for r in self.rows}), len(self.rows))

    def test_known_terminal_and_cutoff_are_not_equivalent(self):
        same = next(r for r in self.rows if r.accession == r.last and r.authors_deposition)
        unresolved = replace(same, terminal_observed=0, authors_deposition=0)
        other = replace(same, authors_deposition=0)
        cohort = (same, unresolved, other)
        coding = "authors_deposition"
        self.assertEqual(counts(cohort, coding, 1)["bounds"], [Fraction(1, 3)] * 2)
        self.assertEqual(counts(cohort, coding, 2)["bounds"], [Fraction(1, 3), Fraction(2, 3)])
        with self.assertRaisesRegex(ValueError, "from accession"):
            counts((replace(same, accession=same.accession-1),), coding, 1)

    def test_reject_unpinned_source_before_parsing(self):
        with TemporaryDirectory() as temp:
            malformed = Path(temp) / "wrong.tab"
            malformed.write_text("not the archival release")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                read_source(malformed)
