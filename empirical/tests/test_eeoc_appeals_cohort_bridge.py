from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

from empirical.eeoc_appeals.cohort_bridge import SOURCE, cohort_snapshot, evaluate, report


class AppealsCohortBridgeTests(unittest.TestCase):
    def test_fiscal_2025_separate_cohorts_not_flow_ratio(self):
        newest = report()["rows"][-1]
        c = newest["conditional_no_fear_cohorts"]
        self.assertEqual((c["prior_pending"], c["current_pending"]), (1183, 2497))
        self.assertEqual((c["prior_absent"], c["current_absent"]), (4029, 1282))
        self.assertEqual(c["current_absent_bounds_without_split"], [99, 3779])
        self.assertEqual(Fraction(*c["current_not_pending_share"]), Fraction(1282, 3779))
        self.assertEqual(Fraction(*newest["cbj_resolutions_per_receipt_not_a_probability"]),
                         Fraction(5292, 3779))
        self.assertEqual(newest["no_fear_reported_mean_days"], 452)

    def test_report_vintage_differences_are_retained(self):
        rows = report()["rows"]
        self.assertEqual([r["no_fear_earlier_row_scope"] for r in rows],
                         ["heading_interpretation_only"] * 2 + ["literal_and_heading_agree"])
        self.assertEqual([r["no_fear_implied_outflow"] for r in rows], [3752, 3134, 5311])
        self.assertEqual([r["no_fear_implied_outflow_minus_cbj_resolutions"] for r in rows],
                         [22, -28, 19])
        self.assertEqual([r["cbj_workload_minus_opening_and_receipts"] for r in rows], [0, 0, 7])
        self.assertEqual([r["cbj_closing_minus_unresolved_workload"] for r in rows], [0, 0, 0])
        self.assertEqual(rows[1]["no_fear_minus_cbj_common_margins"],
                         dict(opening=-1, filed=-1, closing=26))

    def test_sharp_bounds_independent_exhaustive_stock_partitions(self):
        for opening, filed in product(range(7), repeat=2):
            by_closing = {}
            for p, n in product(range(opening+1), range(filed+1)):
                by_closing.setdefault(p+n, []).append((p, n))
            for closing, pairs in by_closing.items():
                bounds = sorted({filed-n for _, n in pairs})
                self.assertEqual(bounds, list(range(bounds[0], bounds[-1]+1)))
                for p, n in pairs:
                    row = cohort_snapshot(opening, filed, closing, p)
                    self.assertEqual(row["current_absent_bounds_without_split"], [bounds[0], bounds[-1]])
                    self.assertEqual(row["current_absent"], filed-n)
                    self.assertEqual(row["current_absent"] + row["prior_absent"], opening+filed-closing)
                    if not filed:
                        self.assertIsNone(row["current_not_pending_share"])

    def test_invalid_partition_and_source_alignment(self):
        for row in [(0, 1, 2, 0), (0, 1, 1, 1), (1, 1, 0, 1),
                    (1, 1, 2, -1), (True, 1, 1, 0)]:
            with self.assertRaises(ValueError):
                cohort_snapshot(*row)
        self.assertIsNone(cohort_snapshot(0, 0, 0, 0)["pooled_not_pending_share"])
        bad = deepcopy(json.loads(SOURCE.read_bytes()))
        bad["cbj"]["rows"][0]["year"] = 2022
        with self.assertRaises(ValueError):
            evaluate(bad)

    def test_checked_report_exact_replay(self):
        path = Path(__file__).resolve().parents[2] / "validation/eeoc_appeals_cohort_bridge/report.json"
        self.assertEqual(json.dumps(report(), indent=2, sort_keys=True) + "\n", path.read_text())
