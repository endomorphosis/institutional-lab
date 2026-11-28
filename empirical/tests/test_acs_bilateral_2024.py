import json
from pathlib import Path
import tempfile
import unittest

from validation.acs_bilateral_2024 import assay


class ACSBilateral2024(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = assay.load_normalized(assay.ROOT / "routes.csv")
        cls.margins, cls.total = assay.published_margins()

    def test_pinned_report_and_mass_accounting(self):
        report = assay.summarize(self.data, self.margins, self.total)
        self.assertEqual(report, json.loads((assay.ROOT / "report.json").read_bytes()))
        self.assertEqual(report["route_counts"], {
            "published_positive": 2055, "published_zero": 240,
            "suppressed": 255, "structural_diagonal": 51,
        })
        self.assertTrue(report["fixed_margin_completion_exists"])
        self.assertEqual(report["national_interstate"], 7157607)
        self.assertEqual(report["published_mass"], 7129487)
        self.assertEqual(report["suppressed_aggregate_residual"], 28120)
        for side in ("origin", "destination"):
            residual = report[f"suppressed_residual_by_{side}"]
            self.assertEqual(len(residual), 51)
            self.assertGreaterEqual(min(residual.values()), 0)
            self.assertEqual(sum(residual.values()), 28120)

    def test_route_orientation_and_masks(self):
        grid = assay.read_grid(self.data)
        self.assertEqual(grid["41", "53"], (32341, 4186))
        self.assertEqual(grid["53", "41"], (20388, 3359))
        self.assertEqual(grid["01", "38"], (0, 175))
        self.assertIsNone(grid["01", "11"])
        self.assertIsNone(grid["01", "01"])
        self.assertNotIn(("72", "01"), grid)

    def test_rejects_malformed_masks_or_universe(self):
        for old, new, pattern in (
            (b"01,01,not_applicable,,", b"01,01,published,0,0", "diagonal"),
            (b"01,11,suppressed,,", b"01,11,suppressed,0,0", "off-diagonal"),
            (b"01,11,suppressed,,", b"01,11,published,1,N", "off-diagonal"),
            (b"01,11,suppressed,,", b"01,72,suppressed,,", "invalid or duplicate"),
            (b"01,11,suppressed,,", b"01,12,suppressed,,", "invalid or duplicate"),
            (b"01,11,suppressed,,\n", b"", "incomplete"),
        ):
            with self.subTest(new=new), self.assertRaisesRegex(ValueError, pattern):
                assay.read_grid(self.data.replace(old, new, 1))

    def test_rejects_equal_totals_with_impossible_support(self):
        tampered = self.data.replace(b"01,11,suppressed,,", b"01,11,published,0,0", 1)
        # Turn every originally suppressed route into a numeric zero, preserving
        # the national margins and numeric mass but leaving no feasible support.
        tampered = tampered.replace(b",suppressed,,", b",published,0,0")
        with self.assertRaisesRegex(ValueError, "no feasible table"):
            assay.summarize(tampered, self.margins, self.total)

    def test_normalized_hash_rejects_tamper(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "routes.csv"
            path.write_bytes(self.data + b"\n")
            with self.assertRaisesRegex(ValueError, "normalized route grid hash"):
                assay.load_normalized(path)
