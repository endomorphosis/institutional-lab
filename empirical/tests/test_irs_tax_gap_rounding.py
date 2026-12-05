import shutil
import tempfile
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

from empirical.irs_tax_gap_rounding import replay


class IrsTaxGapRoundingTest(unittest.TestCase):
    def test_retained_order_and_estate_witnesses(self):
        result = replay.assess(replay.sources())
        self.assertEqual(replay.pretty(result), (replay.HERE / "report.json").read_text())
        self.assertEqual(result["strict_row_order_if_separated"],
                         ["estate", "corporation_income", "individual_income", "all_taxes", "employment"])
        self.assertFalse(result["common_rate_compatible_with_all_four_tax_types"])
        estate = result["by_tax_row"]["estate"]
        self.assertFalse(estate["unreconciled_display_share_in_bounds"])
        self.assertEqual(estate["lower_witness"], {"gross": "9/2", "combined_late": "81/20",
                                                   "net": "9/20", "share": "9/10"})
        self.assertEqual(estate["upper_witness"], {"gross": "97/20", "combined_late": "9/2",
                                                   "net": "7/20", "share": "90/97"})

    def test_corner_method_matches_small_half_unit_grid(self):
        for gross, late, net in [("2", "1", "1"), ("4", "1", "2"), ("3", "0", "3")]:
            limits = [replay._rounding_interval(v) for v in (gross, late, net)]
            grid = [Fraction(k, 2) for k in range(11)]
            ratios = [l / (l + n) for l, n in product(grid, repeat=2)
                      if all(lo <= v <= hi for (lo, hi), v in zip(limits, (l + n, l, n), strict=True))]
            b = replay._row_bounds(gross, late, net)
            self.assertEqual((Fraction(b["lower_witness"]["share"]), Fraction(b["upper_witness"]["share"])),
                             (min(ratios), max(ratios)))

    def test_inconsistent_or_unidentified_denominator_rejected(self):
        with self.assertRaisesRegex(ValueError, "cannot reconcile"):
            replay._row_bounds("5", "1", "1")
        with self.assertRaisesRegex(ValueError, "positive gross"):
            replay._row_bounds("0", "0", "0")
        with self.assertRaisesRegex(ValueError, "displayed number"):
            replay._rounding_interval("#")

    def test_wrong_raw_bytes_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "fake.pdf"
            bad.write_bytes(b"not the pinned source")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                replay.validate_pdf(bad, replay.sources())

    def test_raw_projections_reconcile_to_transcription(self):
        src = replay.sources()
        path = replay.HERE.parents[2] / "source" / src["raw_pdf"]["filename"]
        if not path.is_file() or shutil.which("pdftotext") is None:
            self.skipTest("place the pinned PDF in ../source and install pdftotext for raw replay")
        replay.validate_pdf(path, src)
        src["rows"]["estate"][-1] = "0.5"
        with self.assertRaisesRegex(ValueError, "disagrees"):
            replay.validate_pdf(path, src)
