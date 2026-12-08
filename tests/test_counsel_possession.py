from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from validation.counsel_possession.assay import Endpoint, comparison, display_error_band, render
from validation.counsel_possession.source_replay import extract


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "validation/counsel_possession"
DISTRICT = ROOT.parent / "district-court.pdf"
HOUSING = ROOT.parent / "housing-court.pdf"


class CounselPossessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((DATA / "report.json").read_bytes())

    def test_exact_frozen_report(self):
        self.assertEqual(render(), (DATA / "report.json").read_bytes())

    def test_district_proxy_gaps_hold_under_display_tolerance(self):
        self.assertEqual([x["proxy_minus_actual_pp"] for x in self.report["comparisons"][:2]], [-30, -20])
        self.assertEqual([x["display_only_bounds_pp"] for x in self.report["comparisons"][:2]],
                         [["-32", "-28"], ["-22", "-18"]])

    def test_housing_contact_frame_matters(self):
        r = self.report["endpoint_contrasts_pp"]
        self.assertEqual((r["housing_all_actual"], r["housing_complaint_actual"]), (1, 8))
        judge, writ = self.report["comparisons"][2:4]
        self.assertEqual(judge["display_only_bounds_pp"], ["-5", "-1"])
        self.assertEqual(writ["display_only_bounds_pp"], ["-4", "0"])
        self.assertEqual(writ["display_only_strict_sign"], "not_strict")
        self.assertEqual([x["mismatches"] for x in self.report["comparisons"][4:]],
                         [["scope"], ["scope"], ["weight"], ["weight"]])
        self.assertTrue(all("proxy_minus_actual_pp" not in x for x in self.report["comparisons"][4:]))

    def test_display_edges_and_cross_site_refusal(self):
        self.assertEqual(display_error_band(0), (0, F(1, 2)))
        self.assertEqual(display_error_band(100), (F(199, 2), 100))
        a = Endpoint("actual", "A", "same", "unweighted", "actual", 1, 2, "p1")
        j = Endpoint("judgment", "B", "same", "unweighted", "judgment", 1, 2, "p1")
        self.assertEqual(comparison(j, a)["mismatches"], ["site"])
        with self.assertRaises(ValueError):
            Endpoint("invalid", "A", "same", "unweighted", "actual", True, 2, "p1")

    @unittest.skipUnless(DISTRICT.exists() and HOUSING.exists() and shutil.which("pdftotext"),
                         "both source PDFs and pdftotext are required")
    def test_two_pinned_pdfs_match_all_eight_rows(self):
        observed = extract(DISTRICT, HOUSING)
        expected = {o["id"]: (o["treated"], o["control"])
                    for o in json.loads((DATA / "source.json").read_bytes())["rows"]}
        self.assertEqual(observed, expected)
        with tempfile.TemporaryDirectory() as tmp:
            corrupted = Path(tmp) / "wrong.pdf"
            corrupted.write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, "District Court"):
                extract(corrupted, HOUSING)
            with self.assertRaisesRegex(ValueError, "Housing Court"):
                extract(DISTRICT, corrupted)
