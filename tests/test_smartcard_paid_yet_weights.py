"""Protect the distinction between weighted and unweighted receipt."""
from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import unittest

from validation.smartcard_paid_yet_weights.assay import build, bounds, render, summarize
from validation.smartcard_paid_yet_weights.source_replay import verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"validation"/"smartcard_paid_yet_weights"
PDF=ROOT.parent/"smartcards.pdf"


class SmartcardPaidYetWeightTests(unittest.TestCase):
    def setUp(self):
        self.source=json.loads((DATA/"source.json").read_bytes())

    def test_exact_receipt_without_pdf(self):
        report=build(self.source)
        self.assertEqual(render(report),(DATA/"report.json").read_text())
        self.assertIsNone(report["empirical_count_rate"])
        self.assertIsNone(report["empirical_fixed_deadline_rate"])

    def test_exact_center_and_display_envelopes(self):
        rows=build(self.source)["positive_weight_ratio_assays"]
        anchors=[(F(9,10),F(9,10)),(F(3,4),F(27,28)),(F(1,2),F(81,82))]
        rounded=[(F(17,20),F(19,20)),(F(17,26),F(57,58)),(F(17,44),F(171,172))]
        for ans,a,b in zip(rows,anchors,rounded,strict=True):
            self.assertEqual(tuple(ans["exact_center_interval"]),a)
            self.assertEqual(tuple(ans["conditional_display_envelope"]),b)
            for key,point,anchor in (("lower_witness",a[0],F(9,10)),("upper_witness",a[1],F(9,10)),
                                    ("lower_rounding_witness",b[0],F(17,20)),
                                    ("upper_rounding_witness",b[1],F(19,20))):
                w=ans[key]
                self.assertEqual(summarize(w["paid"],w["unpaid"]),
                                 {"count_share":point,"weighted_share":anchor})

    def test_vary_count_not_weighted_share(self):
        self.assertEqual(summarize((1,9),(1,1)),{"count_share":F(1,2),"weighted_share":F(9,10)})
        self.assertEqual(summarize((81,1),(1,9)),{"count_share":F(81,82),"weighted_share":F(9,10)})
        for r in (1,9):
            self.assertEqual(bounds(F(0),r),(0,0))
            self.assertEqual(bounds(F(1),r),(1,1))

    def test_reject_bad_inputs_and_other_clocks(self):
        for q,r in ((F(-1),9),(F(2),9),(0.9,9),(F(9,10),True),(F(9,10),0)):
            with self.subTest(q=q,r=r),self.assertRaises(ValueError):
                bounds(q,r)
        for a,b in (((1,0),(2,1)),((0,1),(0,1)),((True,1),(2,1))):
            with self.subTest(a=a,b=b),self.assertRaises(ValueError):
                summarize(a,b)
        for field,x in (("weight","population_count"),("unit","household"),
                        ("outcome","received_by_work_day_14"),("columns",[1,2]),
                        ("cases",[11854]*4)):
            with self.subTest(field=field),self.assertRaises(ValueError):
                build(self.source|{field:x})

    @unittest.skipUnless(PDF.is_file() and shutil.which("pdftotext"),"optional pinned manuscript or Poppler unavailable")
    def test_primary_table_and_appendix(self):
        self.assertEqual(verify(PDF,self.source)["first_vs_last_p"],[".19",".21"])
        with self.assertRaises(ValueError):
            verify(PDF,self.source|{"appendix_text_page":81})
