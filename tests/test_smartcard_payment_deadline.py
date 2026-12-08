"""Reproduce the timing receipt and protect the distinct source clock."""
from fractions import Fraction
import json
from pathlib import Path
import shutil
import unittest

from validation.smartcard_payment_deadline.assay import build, render, summarize, variable_center
from validation.smartcard_payment_deadline.source_replay import verify

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"validation"/"smartcard_payment_deadline"
PDF = ROOT.parent/"smartcards.pdf"


class SmartcardPaymentDeadlineTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((DATA/"source.json").read_bytes())

    def test_receipt_reproducible_without_raw_data(self):
        report = build(self.source)
        self.assertEqual(render(report),(DATA/"report.json").read_text())
        self.assertIsNone(report["empirical_deadline_share"])

    def test_fixed_median_witnesses_and_inclusive_cutoff(self):
        for (lag,n),expected in ((([[18,3],[34,2],[50,3]],8),0),
                                 (([[14,3],[34,4],[54,3]],10),Fraction(3,10))):
            r = summarize([[34,lag]],14)
            self.assertEqual((r["count"], r["mean_lag"], r["mean_absolute_deviation"], r["timely_share"]),
                             (n,34,12,expected))
            self.assertEqual(summarize([[34,lag]],13)["timely_count"],0)

    def test_variable_reference_breaks_fixed_reference_ceiling(self):
        for n in (2,4,20,100):
            r = summarize(variable_center(n),14)
            self.assertEqual((r["count"],r["mean_lag"],r["mean_absolute_deviation"],r["timely_share"]),
                             (8*n,34,12,Fraction(n-1,n)))
            self.assertGreater(r["timely_share"],Fraction(3,10))

    def test_guard_does_not_accept_wrong_mark_or_units(self):
        for field, value in (("unit","household-week"),("time_unit","minutes"),("lag_start","work_done"),
                             ("lag_end","payment_authorized"),("deviation_reference","pooled_mean"),
                             ("deadline_inclusive_days",13),("cases",[7201]*4)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                build(self.source | {field:value})

    def test_invalid_median_ambiguous_median_and_mass(self):
        for x in ([[34,[[14,1],[54,1]]]], [[34,[[14,2],[34,1]]]],
                  [[34,[[34,True]]]], [[34,[[-1,1],[34,5]]]], []):
            with self.subTest(x=x), self.assertRaises(ValueError):
                summarize(x,14)
        with self.assertRaises(ValueError):
            variable_center(1)

    @unittest.skipUnless(PDF.is_file() and shutil.which("pdftotext"),"optional pinned manuscript or Poppler unavailable")
    def test_pinned_pdf_transcription_and_clock(self):
        self.assertEqual(verify(PDF,self.source),{k:self.source[k]
                         for k in ("cases","control_mean","effect","se")})
        with self.assertRaises(ValueError):
            verify(PDF,self.source | {"threshold_pdf_page":33})
