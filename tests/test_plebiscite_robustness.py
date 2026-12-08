from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from validation.plebiscite_robustness.assay import MULTIPLIER, difference, render
from validation.plebiscite_robustness.source_replay import extract


ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "validation/plebiscite_robustness"
PDF = ROOT.parent / "olken-plebiscite.pdf"


class PlebisciteRobustnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((TABLE / "report.json").read_bytes())

    def test_exact_frozen_report_and_full_table(self):
        self.assertEqual(render(), (TABLE / "report.json").read_bytes())
        self.assertEqual(len(self.report["rows"]), 9)
        self.assertEqual(self.report["all_contrasts"], {"all": 0, "none": 1, "some": 53})
        self.assertEqual(self.report["all_controls_contrasts"], {"all": 0, "none": 0, "some": 9})

    def test_anything_variance_threshold_has_both_admissible_sides(self):
        r = self.report["rows"]["anything"]["comparisons"][-1]
        self.assertEqual(r["change_thousandths"], -66)
        self.assertEqual(r["se_range_thousandths"], [8, 104])
        rho = F(r["rho_strictly_greater_than"])
        self.assertEqual(rho, F(2584735, 3226944))
        for x, crosses in [(F(0), False), (F(4, 5), False), (rho, False), (F(5, 6), True)]:
            scaled = MULTIPLIER**2 * (56**2 + 48**2 - 2*56*48*x)
            self.assertEqual(66**2 > scaled, crosses)

    def test_all_none_and_degenerate_equality(self):
        self.assertEqual(difference((0, 1), (100, 1))["reference_crossing"], "all")
        self.assertEqual(difference((8, 1), (8, 1))["reference_crossing"], "none")
        self.assertEqual(difference((0, 4), (49, 29))["reference_crossing"], "none")
        with self.assertRaises(ValueError):
            difference((8, 0), (8, 1))
        with self.assertRaises(ValueError):
            difference((True, 1), (8, 1))

    def test_lone_never_crossing_comparison(self):
        reported = [(key, r["column"]) for key, row in self.report["rows"].items()
                    for r in row["comparisons"] if r["reference_crossing"] == "none"]
        self.assertEqual(reported, [("satisfaction", 3)])

    @unittest.skipUnless(PDF.exists() and shutil.which("pdftotext"), "pinned source PDF and pdftotext required")
    def test_pinned_pdf_reproduces_63_printed_coefficient_and_error_pairs(self):
        expected = json.loads((TABLE / "source.json").read_bytes())["rows"]
        observed = extract(PDF)
        self.assertEqual(json.loads(json.dumps(observed)), expected)
        with tempfile.TemporaryDirectory() as tmp:
            corrupted = Path(tmp) / "wrong.pdf"
            corrupted.write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                extract(corrupted)
