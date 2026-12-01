"""Validate join integrity, missing completion scope, and SDR arithmetic."""
from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from empirical.htops_joint_hardship import assay


MAIN = """SCRAMID,HWEIGHT,FD_SUFF,HSE_TEMP
a,80,2.0,2.0
b,7,3.0,2.0
c,10,1.0,1.0
d,3,4.0,1.0
e,5,3.0,-99.0
f,15,-99.0,2.0
g,5,-99.0,-99.0
"""
REP = """SCRAMID,HWEIGHT0,HWEIGHT1
g,5,5
d,3,7
c,10,12
b,7,2
a,80,79
e,5,5
f,15,15
"""


class HTOPSJointHardshipTest(unittest.TestCase):
    def test_exact_join_independence_and_missing_scope(self):
        counts, tables = assay.aggregate(StringIO(MAIN), StringIO(REP), 1)
        self.assertEqual(sum(counts.values()), 7)
        full, rep = map(assay.measures, tables)
        self.assertEqual(full["food"], F(1, 10))
        self.assertEqual(full["temperature"], F(13, 100))
        self.assertEqual(full["joint"], F(3, 100))
        self.assertEqual(full["joint_minus_independent"], F(17, 1000))
        self.assertEqual(rep["joint_minus_independent"], F(529, 10000))
        self.assertEqual(full["joint_among_eligible_lower"], F(3, 125))
        self.assertEqual(full["joint_among_eligible_upper"], F(13, 125))

    def test_reject_either_join_loss_and_mismatched_base_weight(self):
        for reps in (REP.replace("d,3,7\n", ""), REP.replace("e,5,5", "d,3,7"),
                     REP.replace("d,3,7", "d,4,7"), REP.replace("d,3,7", "h,3,7")):
            with self.assertRaises(ValueError):
                assay.aggregate(StringIO(MAIN), StringIO(reps), 1)
        with self.assertRaises(ValueError):
            assay.aggregate(StringIO(MAIN + "a,80,2.0,2.0\n"), StringIO(REP), 1)
        with self.assertRaises(ValueError):
            assay.aggregate(StringIO(MAIN.replace("3.0,-99.0", "3.0,-88.0")), StringIO(REP), 1)

    def test_recompute_non_linear_gap_for_every_weight(self):
        counts, (full, varied) = assay.aggregate(StringIO(MAIN), StringIO(REP), 1)
        r = assay.summarize(counts, [full, varied] + [full] * 79)
        g = r["paired_design_estimates"]["joint_minus_independent"]
        self.assertAlmostEqual(g["replicate_standard_error"], (F(4, 80) * F(359, 10000)**2)**0.5)
        self.assertAlmostEqual(g["normal_90_interval"][1] - g["estimate"],
                               1.645 * g["replicate_standard_error"])

    def test_weight_validation_and_pin(self):
        self.assertEqual(assay.weight("1.00000000000001"), assay.SCALE + 1)
        self.assertEqual(assay.weight("33333333333333333333333333333333333333.0"),
                         33333333333333333333333333333333333333 * assay.SCALE)
        for v in ("-1", "inf", "nan", "x", "0.000000000000001"):
            with self.assertRaises(ValueError):
                assay.weight(v)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.zip"
            path.write_bytes(b"not the release")
            with self.assertRaises(ValueError):
                assay.report(path)

    def test_committed_aggregate_reconciles(self):
        r = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(r["source_zip_sha256"], assay.SHA)
        self.assertEqual((r["eligible_n"], r["paired_n"]), (14044, 12778))
        cat = r["response_cells"]
        self.assertEqual(sum(c["n"] for c in cat.values()), r["eligible_n"])
        self.assertEqual(cat["yes/yes"]["n"], 122)
        denominator = sum(cat[k]["weight_scaled"] for k in ("no/no", "no/yes", "yes/no", "yes/yes"))
        result = r["paired_design_estimates"]
        self.assertEqual(result["joint"]["estimate"], float(F(cat["yes/yes"]["weight_scaled"], denominator)))
        lower, upper = result["joint_minus_independent"]["normal_90_interval"]
        self.assertLess(0, lower)
        self.assertLess(lower, upper)
