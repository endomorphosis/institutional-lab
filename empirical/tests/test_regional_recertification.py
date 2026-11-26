from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import recertification as r


class RegionalRecertificationTest(unittest.TestCase):
    def test_independent_closed_form_and_conservation(self):
        for n in range(1,100):
            for d in range(1,15):
                x=r.matched(F(n,d))
                self.assertEqual(x["origin_loss"], F(1050*d-570*n,3*n+5*d))
                self.assertEqual(sum(x["certified_shares"]),1)
                self.assertEqual(sum(x["change_in_allocated_capacity"]),0)
                self.assertEqual(x["origin_loss"]<=0,19*n>=35*d)
        self.assertEqual(r.matched(1)["origin_loss"],60)
        self.assertEqual(r.matched(F(35,19))["origin_loss"],0)
        self.assertEqual(r.matched(2)["origin_loss"],-F(90,11))

    def test_reproduces_published_rounding(self):
        rows = r.auditor_rows()
        for row in rows.values():
            self.assertEqual(row["replayed_index"],row["published_index"])
            self.assertEqual(F(row["replayed_ratio"]),F(row["published_ratio"]))
            self.assertEqual(row["replayed_distribution_with_printed_precision"],
                             row["published_distribution"])
        self.assertEqual(rows["Andover"]["distribution_without_ratio_rounding"],5945118)
        self.assertEqual(rows["Andover"]["published_distribution"],5945119)

    def test_guard_and_report(self):
        for pop,capacity in [((),()),((1,2),(1,)),((0,0),(1,1)),((1,1),(1,0))]:
            with self.assertRaises(ValueError):
                r.normalized_shares(pop,capacity)
        with self.assertRaises(ValueError):
            r.matched(0)
        expected=json.dumps(r.report(),indent=1,sort_keys=True,default=str)+"\n"
        self.assertEqual(Path(r.__file__).with_name("recertification_report.json").read_text(),expected)
