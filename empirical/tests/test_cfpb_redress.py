from fractions import Fraction as Q
import json
from pathlib import Path
import unittest

from empirical.cfpb_redress.benchmark import Distribution, parse_layout, robust_reversals, summary


class CFPBRedressTests(unittest.TestCase):
    def test_parse_and_reconcile_total(self):
        text = """TABLE 9: CIVIL PENALTY FUND DISTRIBUTIONS CONCLUDED IN FISCAL YEAR 2025
        A       $1,001         $501         10          99%         FY25 Q2
        B       $250           $249          9          61%         FY25 Q3
        Total   $1,251         $750         19
        """
        rows = parse_layout(text, 2025, ["A", "B"])
        self.assertEqual(rows, [Distribution("A", 1001, 501, 10, 99, "FY25 Q2"),
                                Distribution("B", 250, 249, 9, 61, "FY25 Q3")])
        for bad in (text.replace("$750", "$751"), text.replace("FY25 Q2", "FY24 Q2"),
                    text.replace("Total", "Not Total")):
            with self.assertRaises(ValueError):
                parse_layout(bad, 2025, ["A", "B"])

    def test_half_point_bounds_clip_and_compose(self):
        a = Distribution("A", 200, 100, 5, 100, "FY25 Q2")
        b = Distribution("B", 100, 75, 8, 0, "FY25 Q3")
        self.assertEqual(a.claimed(Q(1, 2)), (Q(199, 2), Q(100)))
        self.assertEqual(b.claimed(Q(1, 2)), (Q(0), Q(3, 8)))
        self.assertEqual(summary([a, b])["claimed_dollars_half_point"], ["199/2", "803/8"])
        with self.assertRaises(ValueError):
            Distribution("invalid", 10, 11, 2, 100, "FY25 Q2")

    def test_reversal_requires_strictly_separated_bands(self):
        a = Distribution("high take-up", 100, 10, 2, 99, "FY25 Q2")
        b = Distribution("high completion", 100, 100, 4, 60, "FY25 Q2")
        self.assertEqual(robust_reversals([a, b]), [
            {"higher_claimed_share_of_sent": a.label, "higher_claimed_share_of_allocation": b.label}])
        c = Distribution("overlap", 100, 100, 4, 98, "FY25 Q2")
        self.assertEqual(robust_reversals([a, c]), [])

    def test_frozen_report_matches_recomputed_summaries(self):
        path = Path(__file__).resolve().parents[2] / "validation/cfpb_redress/report.json"
        report = json.loads(path.read_bytes())
        checks = {"2024": (184063323, 169512609, 317807, 0),
                  "2025": (80288827, 35805076, 71727, 8)}
        for year, block in report["cohorts"].items():
            rows = [Distribution(r["label"], r["allocated"], r["sent"], r["count"],
                                 r["displayed_claim_percent_of_sent"], r["quarter"])
                    for r in block["rows"]]
            a, d, n, reversals = checks[year]
            self.assertEqual(summary(rows), block["cohort"])
            self.assertEqual((block["cohort"]["allocated"], block["cohort"]["sent"],
                              block["cohort"]["count"]), (a, d, n))
            self.assertEqual(robust_reversals(rows), block["robust_reversals_one_point"])
            self.assertEqual(len(block["robust_reversals_one_point"]), reversals)
