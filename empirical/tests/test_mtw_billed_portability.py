"""Reproduce source rows and exhaust a grid of hypothetical rounding errors."""
from itertools import product
from pathlib import Path
import shutil
import tempfile
import unittest

from empirical.mtw_billed_portability import replay as r


class MtwBilledPortabilityTest(unittest.TestCase):
    def test_retained_report_and_disagreeing_outbound_metrics(self):
        out, ins = (r.report()[x] for x in ("port_outs", "port_ins"))
        self.assertEqual(r.pretty(r.report()), (r.HERE / "report.json").read_text())
        self.assertEqual(out["published"]["mean_count"]["difference"], "55.5")
        self.assertEqual(out["published"]["median_count"]["difference"], "-11.3")
        self.assertEqual(out["published"]["mean_share_pct"]["difference"], "-0.5")
        for scope, band, positive, negative in (
            (out, [-60, -40], 60, 40), (ins, [100, 120], -100, -120),
        ):
            spec = scope["hypothetical_fixed_reference_denominator"]
            self.assertEqual(spec["billed_gap_using_arm_display_rounding_only_bp"], band)
            self.assertEqual(spec["positive_guaranteed_only_if_absorbed_difference_strictly_above_bp"], positive)
            self.assertEqual(spec["negative_guaranteed_only_if_absorbed_difference_strictly_below_bp"], negative)

    def test_exact_against_independent_rounding_completions(self):
        for a, b in [(260, 310), (430, 320)]:
            for d in range(-121, 62):
                possible = [a + e - (b + f) + d for e, f in product(range(-5, 6), repeat=2)]
                band = r.inclusive_band(a, b, d)
                self.assertEqual(band, (min(possible), max(possible)))
                expected = ("positive" if all(v > 0 for v in possible) else
                            "negative" if all(v < 0 for v in possible) else "not_strictly_identified")
                self.assertEqual(r.sign_of_band(*band), expected)

    def test_reject_noninteger_or_bad_display_band_and_wrong_pdf(self):
        for args in [(260, 310, 0.5), (260, 310, True), (0, 310, 0), (260, 310, 0, -1)]:
            with self.assertRaises(ValueError):
                r.inclusive_band(*args)
        with tempfile.TemporaryDirectory() as folder:
            fake = Path(folder) / "fake.pdf"
            fake.write_bytes(b"%PDF-1\n")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                r.verify_pdf(fake)

    def test_verify_pinned_pages_when_source_present(self):
        p = r.HERE.parents[2] / "source" / r.SOURCE["filename"]
        if not p.is_file() or shutil.which("pdftotext") is None:
            self.skipTest("provide the pinned Abt PDF in ../source and install pdftotext")
        self.assertEqual(r.verify_pdf(p), r.ROWS)
