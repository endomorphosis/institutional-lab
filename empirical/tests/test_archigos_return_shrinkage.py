from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.archigos_return_shrinkage import assay


class ReturnShrinkageTest(unittest.TestCase):
    def test_gain_bounds_against_direct_squared_losses(self):
        classes = assay.risks.CLASSES
        base = dict(zip(classes, map(F, ("1/2", "1/4", "1/4", "0", "0")), strict=True))
        split = dict(zip(classes, map(F, ("1/4", "1/4", "0", "1/2", "0")), strict=True))
        labels = classes[:3]
        lo, hi, b = assay.coefficients(base, split, labels)
        for w in map(F, ("0", "1/7", "1/2", "1")):
            mix = {k: (1-w)*base[k] + w*split[k] for k in classes}
            direct = [sum(assay.risks.onehot_gap(base, mix, y).values()) for y in labels]
            self.assertEqual(min(direct), w*lo - w*w*b)
            self.assertEqual(max(direct), w*hi - w*w*b)

    def test_identical_forecast_has_no_strict_gain(self):
        base = {k: F(1, 5) for k in assay.risks.CLASSES}
        row = assay.curve_rows([(base, base, assay.risks.CLASSES)])
        self.assertIsNone(row["strict_lower_gain"])
        self.assertIsNone(row["strict_upper_gain"])
        self.assertEqual(row["half_split_gain_bounds"], [0, 0])

    def test_open_and_closed_weight_endpoints(self):
        tie = assay._positive_weights(F(1), F(1))
        full = assay._positive_weights(F(2), F(1))
        self.assertEqual(tie, {"upper": 1, "upper_included": False})
        self.assertEqual(full, {"upper": 1, "upper_included": True})
        self.assertEqual(assay._intersection([tie, full]), tie)
        self.assertIsNone(assay._intersection([tie, None]))

    def test_published_break_even_is_a_tie(self):
        r = json.loads(Path(assay.__file__).with_name("report.json").read_bytes())
        lower = r["evaluation"]["held_out"]["dated"]
        w = F(r["common_strict_lower_gain_by_window"]["held_out"]["upper"])
        self.assertEqual(w*F(lower["lower_slope"]) - w*w*F(lower["curvature_magnitude"]), 0)
        self.assertIsNone(r["common_strict_lower_gain_across_all"])

    def test_raw_archive_replay_when_available(self):
        raw = Path(__file__).resolve().parents[3] / "source" / "Archigos_4.1_stata14.dta"
        if not raw.is_file():
            self.skipTest("optional pinned leader archive not staged")
        value = assay.report(assay.prior.read_records(raw))
        actual = (json.dumps(value, default=str, indent=2, sort_keys=True) + "\n").encode()
        self.assertEqual(actual, Path(assay.__file__).with_name("report.json").read_bytes())
