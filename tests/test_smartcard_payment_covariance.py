import json
from itertools import product
from pathlib import Path
import tempfile
import unittest

from validation.smartcard_payment_covariance.assay import build, infer, render, rho, rounded
from validation.smartcard_payment_covariance.source_replay import verify


ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"validation"/"smartcard_payment_covariance"
PDF=ROOT.parent/"smartcards.pdf"


class SmartcardPaymentCovarianceTests(unittest.TestCase):
    def setUp(self):
        self.source=json.loads((DATA/"source.json").read_bytes())

    def test_exact_report_retains_design_applicability(self):
        actual=render()
        self.assertEqual(actual,(DATA/"report.json").read_bytes())
        d=json.loads(actual)["panels"]
        for p,(n,rr) in zip(d.values(),((5143,["761/1426","33/50"]),(3330,["203/270","19681/25466"])),strict=True):
            self.assertEqual(p["unadjusted"]["equal_reported_count"],n)
            self.assertEqual(p["unadjusted"]["correlation_rounding_range"],rr)
            self.assertEqual(p["adjusted"]["status"],"not_a_certified_common_design")

    def test_rounding_not_exact_center_for_effects_or_means(self):
        d=build(self.source)["panels"]
        self.assertEqual(d["SSP"]["unadjusted"]["rounded_common_gap_effect_range"],["-151/20","-149/20"])
        self.assertEqual(d["NREGS"]["unadjusted"]["rounded_common_control_gap_range"],["-20","-39/2"])
        self.assertEqual(d["NREGS"]["unadjusted"]["independent_gap_variance"],"400")
        self.assertEqual(d["NREGS"]["unadjusted"]["paired_reported_gap_variance"],"169")

    def test_corner_ranges_and_positive_sign(self):
        d=build(self.source)["panels"]
        for name in d:
            se=[self.source["panels"][name]["se"][i] for i in (0,2,4)]
            vals=sorted(rho(*args) for args in product(*map(rounded,se)))
            self.assertTrue(all(0<x<1 for x in vals))
            self.assertEqual(d[name]["unadjusted"]["correlation_rounding_range"],[str(vals[0]),str(vals[-1])])

    def test_reject_incompatible_effect_and_missing_design(self):
        with self.assertRaisesRegex(ValueError,"shared linear contrast"):
            infer(["1","2","10"],["12","16","13"])
        with self.assertRaisesRegex(ValueError,"standard errors must be positive"):
            infer(["1","2","-1"],["0","16","13"])
        self.source["panels"]["NREGS"]["cases"][2]=5142
        with self.assertRaisesRegex(ValueError,"different sample counts"):
            build(self.source)

    def test_source_digest_and_primary_replay(self):
        with tempfile.TemporaryDirectory() as d:
            bad=Path(d)/"not-source.pdf"
            bad.write_bytes(b"not the registered PDF")
            with self.assertRaisesRegex(ValueError,"unexpected source"):
                verify(bad,self.source)
        if not PDF.exists():
            self.skipTest("optional pinned Smartcards source PDF unavailable")
        result=verify(PDF,self.source)
        self.assertEqual(result["NREGS"]["cases"][0],5143)
        self.assertEqual(result["SSP"]["se"][4],"3.9")
