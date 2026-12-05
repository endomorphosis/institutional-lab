import shutil
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from empirical.whd_conciliation_payments import replay


class WhdConciliationPaymentsTest(unittest.TestCase):
    def test_retained_report_and_two_denominators(self):
        result = replay.evaluate(replay.sources())
        self.assertEqual(replay.pretty(result), (replay.HERE / "report.json").read_text())
        self.assertEqual(result["non_ffcra_case_share"], "2946/8771")
        self.assertEqual(result["pooled_as_printed_case_share"], "11940/29899")
        ffcra, flsa, _ = result["table2"]
        for field, sign in (("assessed_dollars_per_reported_affected", 1),
                            ("assessed_dollars_per_conciliation", -1)):
            self.assertGreater(sign * (Fraction(ffcra[field]) - Fraction(flsa[field])), 0)

    def test_sharp_endpoints_and_threshold(self):
        result = replay.evaluate(replay.sources())["ffcra_minus_flsa"]
        a, b = Fraction(1982362, 1701), Fraction(6422000, 8351)
        lower, upper = map(Fraction, result["cash_gap_lower_and_upper_if_separate_dollar_shares_in_unit_interval"])
        self.assertEqual((lower, upper), (0 * a - b, a - 0 * b))
        ratio = Fraction(result["cash_break_even_ffcra_paid_share_over_positive_flsa_paid_share"])
        self.assertEqual(a * ratio - b, 0)
        self.assertLess(Fraction(result["cash_gap_at_ffcra_half_and_flsa_full"]), 0)
        self.assertGreater(Fraction(result["cash_gap_at_both_full"]), 0)

    def test_reconciliation_fails_closed(self):
        src = replay.sources()
        src["table2"][1]["cases"] += 1
        with self.assertRaisesRegex(ValueError, "do not reconcile"):
            replay.evaluate(src)
        src = replay.sources()
        src["table2"][1]["published_percent"] = 41
        with self.assertRaisesRegex(ValueError, "does not round"):
            replay.evaluate(src)

    def test_hash_mismatch_before_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "fake.pdf"
            bad.write_bytes(b"not the pinned source")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                replay.validate_pdf(bad, replay.sources())

    def test_raw_source(self):
        src = replay.sources()
        path = replay.HERE.parents[2] / "source" / src["raw_pdf"]["filename"]
        if not path.is_file() or shutil.which("pdftotext") is None:
            self.skipTest("place the pinned PDF in ../source and install pdftotext for raw replay")
        replay.validate_pdf(path, src)
        src["table2"][0]["reported_affected"] -= 1
        with self.assertRaisesRegex(ValueError, "transcription"):
            replay.validate_pdf(path, src)
