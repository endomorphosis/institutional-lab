"""Public plot replay and adversarial completion checks, without the engine."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import shutil
import tempfile
import unittest

from empirical.cmto_later_residence import replay


class CmtoLaterResidenceTest(unittest.TestCase):
    def test_exact_displayed_gaps_and_report(self):
        r = replay.report()
        self.assertEqual((replay.HERE / "report.json").read_text(), replay.pretty(r))
        for key, gaps, change, se in (
            ("no_lease_up_condition", [372, 347, 328, 313], -59, 66),
            ("leased_households", [438, 419, 397, 362], -76, 73),
        ):
            plot = r["published_snapshots"][key]
            self.assertEqual([x["difference"] for x in plot["rows"]], gaps)
            self.assertEqual(plot["reported_initial_to_final_change"], change)
            self.assertEqual(plot["reported_standard_error_of_change"], se)

    def test_matches_explicit_binary_completions(self):
        n_t, n_c = 4, 5
        for o_t, o_c in product(range(1, n_t + 1), range(1, n_c + 1)):
            for s_t, s_c in product(range(o_t + 1), range(o_c + 1)):
                outcomes = [F(s_t + t, n_t) - F(s_c + c, n_c)
                            for t, c in product(range(n_t - o_t + 1), range(n_c - o_c + 1))]
                actual = replay.missing_bounds(F(s_t, o_t), F(s_c, o_c), F(o_t, n_t), F(o_c, n_c))
                self.assertEqual(actual, (min(outcomes), max(outcomes)))

    def test_sensitivity_does_not_inherit_sign_of_endpoint_change(self):
        r = replay.report()["hypothetical_only"]
        self.assertEqual(r["equal_coverage_minimum_for_strictly_positive_final_lower_bound_is_exclusive"],
                         "1000/1313")
        t, c, q = F(501, 1000), F(188, 1000), F(1000, 1313)
        self.assertEqual(replay.missing_bounds(t, c, q, q)[0], 0)
        low = r["scenarios"][0]
        high = r["scenarios"][1]
        self.assertLess(F(low["final_difference"][0]), 0)
        self.assertGreater(F(high["final_difference"][0]), 0)
        lo, hi = map(F, high["change_if_date_completions_unrestricted"])
        self.assertEqual((lo, hi), (F(-559, 1250), F(441, 1250)))
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)

    def test_invalid_inputs_fail_closed(self):
        for fields in [(F(1, 2), 0, 0, 1), (2, 0, 1, 1), (0.5, 0, 1, 1), (0, True, 1, 1)]:
            with self.assertRaises(ValueError):
                replay.missing_bounds(*fields)
        with tempfile.TemporaryDirectory() as loc:
            bad = Path(loc) / "junk.pdf"
            bad.write_bytes(b"%PDF-1\n")
            with self.assertRaisesRegex(ValueError, "pinned"):
                replay.verify_pdf(bad, replay.SOURCES["leased_households"])

    def test_both_pinned_pages_reextract(self):
        sources = replay.HERE.parents[2] / "source"
        if not shutil.which("pdftotext") or any(
                not (sources / s["filename"]).exists() for s in replay.SOURCES.values()):
            self.skipTest("provide both exact CMTO PDFs in ../source and install pdftotext")
        for source in replay.SOURCES.values():
            with self.subTest(figure=source["figure"]):
                shown = replay.verify_pdf(sources / source["filename"], source)
                self.assertEqual(shown, tuple(source[k] for k in ("treatment", "control", "change", "se")))
