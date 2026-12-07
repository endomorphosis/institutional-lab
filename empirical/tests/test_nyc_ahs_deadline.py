from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.nyc_ahs_deadline import report as m


class NycAhsDeadlineTests(unittest.TestCase):
    def test_histogram_and_inclusive_deadline(self):
        r=m.summary(m.extract([[30,2],[31,2]]),30)
        self.assertEqual((r["middle"],r["on_time"],r["median"]),([30,31],2,F(61,2)))
        for bad in ([[-1,2]], [[30,0]], [[True,2]]):
            with self.assertRaises(ValueError):
                m.extract(bad)

    def test_complete_case_synthetic_matches_all_published_rounding(self):
        r=m.report()
        x=r["synthetic_complete_case"]
        self.assertEqual([x[k]["sum"] for k in ("acquisition","master_lease","pooled")],
                         [9484,16378,25862])
        for k,g in r["observed_table"].items():
            for stat in ("mean","median"):
                self.assertLessEqual(abs(x[k][stat]-F(g[stat])),F(1,20))

    def test_rounded_bound_and_attainment(self):
        r=m.report()
        b=r["conditional_complete_case_bound"]
        self.assertEqual((b["acquisition_min"],b["master_lease_max"],b["rate_gap_min"]),
                         (122,107,F(1,216)))
        self.assertEqual(b["equality_case_pooled_center_sum_cap"],F("76.1"))
        self.assertEqual(b["pooled_center_sum_floor"],F("78.9"))
        table=m.read_table()["groups"]
        table["pooled"]["median"]="38.0"
        with self.assertRaises(ValueError):
            m.bound(table,30)

    def test_fixed_split_opposite_rankings(self):
        w=m.report()["fixed_half_split"]
        self.assertEqual(w["omitted"],[80,80])
        self.assertEqual((w["lower"]["acquisition"],w["lower"]["master_lease"]),([122,324],[187,296]))
        self.assertEqual((w["upper"]["acquisition"],w["upper"]["master_lease"]),([202,324],[107,296]))
        self.assertLess(w["lower"]["gap"],0)
        self.assertGreater(w["upper"]["gap"],0)

    def test_all_allocations_and_extrema(self):
        r=m.report()
        x=r["conditional_missing_split_ranges"]
        self.assertEqual([a for a,_,_ in x],list(range(161)))
        self.assertEqual(r["strict_reversal_splits"],161)
        self.assertEqual(min(z[1] for z in x),F(-24526,96019))
        self.assertEqual(max(z[2] for z in x),F(629,2400))

    def test_pinned_design_exact_json_and_independent_enumeration(self):
        generated=m.render()
        self.assertEqual(generated,(m.HERE/"report.json").read_text(encoding="utf-8"))
        self.assertEqual(json.loads(generated)["design_sha256"],m.DESIGN)
        got=subprocess.check_output([sys.executable,str(m.HERE/"independent.py")])
        self.assertEqual(got,(m.HERE/"INDEPENDENT.txt").read_bytes())

    def test_raw_if_supplied_and_pin_guard(self):
        src=Path(__file__).resolve().parents[3]/"source"/"nyc-ahs-2026.pdf"
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"wrong.pdf"
            p.write_bytes(b"not the source")
            with self.assertRaises(ValueError):
                m.verify_pdf(p)
        if not src.is_file():
            self.skipTest("optional pinned NYC DSS PDF unavailable")
        m.verify_pdf(src)
        got=subprocess.check_output([sys.executable,str(m.HERE/"independent.py"),"--source",str(src)])
        self.assertEqual(got,(m.HERE/"INDEPENDENT.txt").read_bytes())
