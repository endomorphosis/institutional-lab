import csv
import io
import itertools
import json
import unittest

from empirical.medicaid_appeal_remedy import replay as m


class MedicaidAppealRemedyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins = json.loads((m.HERE / "sources.json").read_bytes())
        cls.result = m.replay(m.checked(m.HERE / "projection.csv", cls.pins["projection"]))

    def test_exact_frozen_report(self):
        self.assertEqual(self.result, json.loads((m.HERE / "report.json").read_bytes()))

    def test_small_tables_exhaustively(self):
        for n in range(9):
            pop = set(range(n))
            for t in range(n+1):
                topic = set(range(t))
                for f in range(n+1):
                    observed = {len(topic.intersection(xs))
                                for xs in itertools.combinations(pop, f)}
                    lo,hi = m.bounds(n,t,f)
                    self.assertEqual(observed, set(range(lo,hi+1)))

    def test_complement_endpoints(self):
        out = self.result["overlap_intervals"]
        n = self.result["included_margins"]["topic"]
        self.assertEqual(out["denied"]["by_plan"],
                         [n-v for v in reversed(out["any_favorable"]["by_plan"])])

    def test_pooled_containment(self):
        for r in self.result["overlap_intervals"].values():
            self.assertLessEqual(r["pooled"][0],r["by_plan"][0])
            self.assertLessEqual(r["by_plan"][1],r["pooled"][1])
            self.assertLess(r["by_plan_width"],r["pooled_width"])

    def test_discrepancies_not_canceled(self):
        r = self.result["disposition_discrepancies"]
        self.assertEqual((r["positive_rows"],r["negative_rows"]), (57,106))
        self.assertEqual((r["signed_difference"],r["absolute_difference"]), (186,40362))

    def test_count_shapes(self):
        for s in ("0","1281","1,281","1,234,567"):
            self.assertEqual(m.status(s),"numeric")
        for s,v in (("N/A","N/A"),("NR","NR"),("","missing"),(m.MISSING,"missing")):
            self.assertEqual(m.status(s),v)
        for s in ("1,28","-1","1.0","1 281","+1","1,"):
            with self.assertRaises(ValueError):
                m.status(s)

    def test_duplicate_and_extra_measure_rejected(self):
        fields = m.KEY + ("Question_ID","Measure_Number","Response")
        def raw(rows):
            buf=io.StringIO()
            w=csv.writer(buf)
            w.writerow(fields)
            w.writerows(rows)
            return buf.getvalue().encode()
        good=["A","B","1/1/2024","12/31/2024","P",m.MEASURES["total"],"","1"]
        self.assertIn(b'"<absent>"',m.project(raw([good])))
        with self.assertRaises(ValueError):
            m.project(raw([good,good]))
        bad=good.copy()
        bad[-2]="1"
        with self.assertRaises(ValueError):
            m.project(raw([bad]))

    def test_eligibility_support(self):
        r = self.result
        self.assertEqual(sum(r["classification"].values()),676)
        self.assertEqual(r["classification"]["included"],231)
        self.assertEqual(r["classified_support"]["zero_total_rows"],10)
        self.assertEqual(r["included_margins"]["total"],244920)
        self.assertEqual(r["all_numeric_reported_total_sum"],615078)
