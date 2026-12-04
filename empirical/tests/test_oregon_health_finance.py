from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.oregon_health_finance import assay


class OregonHealthFinanceTest(unittest.TestCase):
    def test_exact_replay(self):
        expected = assay.SOURCE.with_name("report.json").read_bytes()
        actual = (json.dumps(assay.replay(), indent=2, sort_keys=True) + "\n").encode()
        self.assertEqual(actual, expected)

    def test_top_group_share_is_not_a_dollar_ranking(self):
        data = json.loads(assay.SOURCE.read_bytes())
        a, b = data["memo_rows"][:2]
        self.assertLess(a[4], b[4])
        self.assertGreater(a[1] * a[4], b[1] * b[4])
        self.assertLess(a[2] * a[5], b[2] * b[5])

    def test_pair_envelope_and_nominal_tie(self):
        pairs = assay.replay()["pairs"]
        self.assertEqual(len(pairs), 10)
        first = pairs[0]
        self.assertEqual(first["option_b_minus_a"], [2, 1])
        h = F(first["hhcc_loss_coefficient_musd"])
        p = F(first["ept_loss_coefficient_musd"])
        ratio = F(first["tie_hhcc_over_ept_loss_fraction_if_ept_positive"])
        self.assertEqual(ratio, F(51211, 123776))
        self.assertEqual(h * ratio + p, 0)
        bounds = list(map(F, first["tie_ratio_display_interval_if_robustly_opposite"]))
        self.assertEqual(bounds, [F(97327, 252413), F(35839, 80897)])
        self.assertLess(bounds[0], ratio)
        self.assertGreater(bounds[1], ratio)
        self.assertIsNone(pairs[2]["tie_ratio_display_interval_if_robustly_opposite"])

    def test_reject_incompatible_sources_and_dollar_mismatch(self):
        raw = json.loads(assay.SOURCE.read_bytes())
        for col, value in [(3, 99999), (6, 800)]:
            data = deepcopy(raw)
            data["memo_rows"][0][col] = value
            if col == 6:
                data["report_r8_top1_combined_per_mille"][0] = value
            with self.assertRaises(ValueError):
                assay.build(data)

    def test_wrong_pdf_fails_closed(self):
        raw = json.loads(assay.SOURCE.read_bytes())
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / raw["pdfs"]["memo"]["filename"]).write_bytes(b"not the source")
            with self.assertRaisesRegex(ValueError, "provenance"):
                assay.verify_pdfs(raw, folder)

    def test_raw_reextract_when_sources_available(self):
        folder = Path(__file__).resolve().parents[3] / "source"
        names = [x["filename"] for x in json.loads(assay.SOURCE.read_bytes())["pdfs"].values()]
        if not all((folder / name).is_file() for name in names):
            self.skipTest("optional original Oregon PDFs unavailable")
        self.assertEqual(assay.replay(folder), assay.replay())
