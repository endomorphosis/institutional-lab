from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.paired_ballot_partial_information import assay


class PartialBallotInformationTests(unittest.TestCase):
    def test_extremes_reconcile_to_the_retained_roster_report(self):
        raw = assay.SOURCE.read_bytes()
        source = json.loads(raw)
        out = assay.build(raw)
        report = Path(assay.__file__).with_name("report.json")
        self.assertEqual(json.loads(json.dumps(out, default=str)), json.loads(report.read_text()))
        for name, record in out["fixtures"].items():
            old = source["fixtures"][name]
            value = "private_advantage_over_always_compliance"
            self.assertEqual(record["blind"][value], F(old["best_blind_advantage"]))
            self.assertEqual(record["both_bits"][value], F(old["roster_informed_advantage"]))
            self.assertEqual(record["both_bits"]["strict_diversion_probability"],
                             F(old["roster_informed_strict_diversion_probability"]))
            for branch in ("compliance_bit", "diversion_bit"):
                self.assertLessEqual(record["blind"][value], record[branch][value])
                self.assertLessEqual(record[branch][value], record["both_bits"][value])
        with self.assertRaisesRegex(ValueError, "pinned"):
            assay.build(raw + b"\n")

    def test_same_recall_margins_different_one_bit_value(self):
        f = assay.build(assay.SOURCE.read_bytes())["fixtures"]
        value = "private_advantage_over_always_compliance"
        self.assertEqual(f["persistent"]["diversion_bit"][value], 1)
        self.assertEqual(f["mixed"]["diversion_bit"][value], F(1891, 1512))
        self.assertEqual(f["mixed"]["compliance_bit"][value], 1)
        self.assertEqual(f["switching"]["compliance_bit"][value], F(503, 378))
        self.assertEqual(f["switching"]["diversion_bit"][value],
                         f["switching"]["both_bits"][value])
        self.assertLess(f["switching"]["compliance_bit"]["strict_diversion_probability"],
                        f["switching"]["both_bits"]["strict_diversion_probability"])

    def test_zero_probability_bin_and_indifference(self):
        law = {"00": F(1, 2), "01": F(1, 6), "10": F(0), "11": F(1, 3)}
        d = assay.evaluate(law, assay.SIGNALS["diversion_bit"], 1, 3)
        self.assertEqual(d["strict_diversion_probability"], F(1, 2))
        self.assertEqual(d["indifference_probability"], F(1, 2))
        self.assertEqual(d["private_advantage_over_always_compliance"], F(1, 2))
        self.assertNotIn("10", assay.evaluate(law, assay.SIGNALS["both_bits"], 1, 3)["bins"])
        with self.assertRaisesRegex(ValueError, "normalized"):
            assay.evaluate({**law, "10": F(1, 2)}, assay.SIGNALS["blind"], 1, 3)
