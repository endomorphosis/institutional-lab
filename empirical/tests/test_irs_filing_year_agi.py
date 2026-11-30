import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from empirical.irs_filing_year_agi import assay


class FilingYearAgiTests(unittest.TestCase):
    def test_signed_cohort_drift_and_zero_are_distinct(self):
        gross = {"01": ((5, 12, 7), (4, 10, 8)), "02": ((4, 12, 8), (4, 10, 8))}
        margins = ({"01": (4, 10), "02": (4, 9)}, {"01": (5, 8), "02": (4, 8)})
        result = assay.summarize(gross, margins, margins)
        a = result["endpoints"]["01"]
        self.assertEqual((a["net_agi_y1_thousands"], a["net_agi_y2_thousands"]), (2, -1))
        self.assertEqual(a["gross_agi_change_thousands"], (-5, -2))
        self.assertEqual(a["net_agi_change_thousands"], -3)
        self.assertEqual(a["gross_minus_domestic_returns"], (1, -1))
        self.assertEqual(result["opposite_agi_sign_between_years"], ["01"])
        self.assertEqual(result["different_agi_sign_between_years"], ["01", "02"])
        self.assertEqual(result["count_opposes_y1"], [])
        self.assertEqual(result["count_opposes_y2"], ["01"])

    def test_gross_uses_only_all_age_all_income_totals(self):
        cols = ["statefips", "agi_stub"]
        cols += [f"{d}flow_{k}_0" for d in ("in", "out") for k in ("n1", "y1_agi", "y2_agi")]

        def encode(records):
            b = io.StringIO()
            writer = csv.writer(b)
            writer.writerow(cols)
            writer.writerows(records)
            return b.getvalue().encode("utf-8-sig")

        total = ["01", 0, 7, 8, 9, 10, 11, 12]
        stratum = ["01", 1, -1, -1, -1, -1, -1, -1]
        with patch.object(assay.source, "FIPS", {"01"}):
            self.assertEqual(assay.read_gross(encode([stratum, total])), {"01": ((7, 8, 9), (10, 11, 12))})
            with self.assertRaisesRegex(ValueError, "duplicate"):
                assay.read_gross(encode([total, total]))
            with self.assertRaisesRegex(ValueError, "incomplete"):
                assay.read_gross(encode([stratum]))
            with self.assertRaisesRegex(ValueError, "suppressed"):
                assay.read_gross(encode([total[:-1]+[-1]]))

    def test_rejects_unpinned_source_bytes(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)
            (p/"2223inmigall.csv").write_bytes(b"wrong source")
            with self.assertRaisesRegex(ValueError, "source digest mismatch"):
                assay.report(p)

    def test_archive_crosschecks_domestic_coverage_and_reversals(self):
        root = Path(assay.__file__).resolve().parent.parent
        data = json.loads((root/"irs_filing_year_agi"/"report.json").read_text())
        prior = json.loads((root/"irs_state_income_mix"/"report.json").read_text())
        expected = {"2223": ["21", "28"], "2324": ["44"]}
        for year, wave in data["waves"].items():
            self.assertEqual(wave["opposite_agi_sign_between_years"], expected[year])
            baseline = prior["waves"][year]["endpoints"]
            self.assertEqual(len(baseline), len(wave["endpoints"]))
            for key, older in zip(sorted(wave["endpoints"]), baseline):
                row = wave["endpoints"][key]
                self.assertEqual(row["domestic_returns"], older["returns"])
                self.assertEqual(row["domestic_agi_y2_thousands"], older["agi_thousands"])
