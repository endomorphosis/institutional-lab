import csv
import json
import unittest
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path

from empirical.borrowit_ct.budget_sensitivity import report, rescale

DATA = Path(__file__).resolve().parents[1] / "borrowit_ct"


class BorrowITBudgetSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = report()

    def test_independent_budget_repricing_all_endpoints(self):
        with (DATA / "fy2026.csv").open(newline="") as f:
            records = list(csv.DictReader(f))
        for adjusted, key in ((False, "raw_gross_and_recomputed_net"),
                              (True, "one_row_reconciliation_sensitivity")):
            gross = [5333 if adjusted and r["town_library"] == "Waterbury - Silas Bronson Library"
                     else int(r["lent"]) for r in records]
            borrow = [int(r["borrowed"]) for r in records]
            p = [max(0, l-b) for l, b in zip(gross, borrow)]
            G, N = sum(gross), sum(p)
            counts = {(True, True): 0, (True, False): 0, (False, True): 0, (False, False): 0}
            for i, j in permutations(range(len(records)), 2):
                pos_i = max(0, gross[i] + 1 - borrow[i])
                pos_j = max(0, gross[j] - (borrow[j] + 1))
                new_net_pool = N - p[i] - p[j] + pos_i + pos_j
                # Independently recompute before and after pool shares,
                # then evaluate the two dollar amounts without using rescale.
                increase = (F(gross[i]+1, G+1) + F(pos_i, new_net_pool)
                            - F(gross[i], G) - F(p[i], N))
                keep = 35_181_900 * increase
                cut = 28_145_550 * increase
                counts[(keep > 35, cut > 35)] += 1
                home = records[j]["town_library"]
                examples = self.output[key]["examples_by_patrons_home_library"]
                if records[i]["town_library"] == "Darien - Darien Library" and home in examples:
                    self.assertEqual(examples[home]["retained_marginal_grant_cents"], keep)
                    self.assertEqual(examples[home]["proposed_marginal_grant_cents"], cut)
            self.assertEqual(self.output[key]["grant_only_threshold_class_counts"], {
                "both": counts[(True, True)], "retained_only": counts[(True, False)],
                "proposed_only": counts[(False, True)], "neither": counts[(False, False)],
            })

    def test_witness_counts_cost_interval_and_retained_report(self):
        self.assertEqual(self.output["proposed_total_dollars"], 562911)
        self.assertEqual(self.output["proposed_exact_each_pool_cents"], 28145550)
        for key in ("raw_gross_and_recomputed_net", "one_row_reconciliation_sensitivity"):
            r = self.output[key]
            self.assertEqual(r["pair_scenarios"], 35910)
            self.assertEqual(r["grant_only_threshold_class_counts"],
                             {"both": 13370, "retained_only": 238, "proposed_only": 0, "neither": 22302})
            lo, hi = r["common_cost_interval_for_selective_reversal_cents_lower_inclusive_upper_exclusive"]
            b, m = [r["examples_by_patrons_home_library"][name] for name in
                    ("Bethlehem - Bethlehem Public Library", "Manchester - Manchester Public Library")]
            for cost in (lo-F(1, 1000), lo, 35, hi-F(1, 1000), hi):
                witness = (m["retained_marginal_grant_cents"] > cost and
                           b["retained_marginal_grant_cents"] > cost and
                           m["proposed_marginal_grant_cents"] > cost and
                           b["proposed_marginal_grant_cents"] <= cost)
                self.assertEqual(witness, lo <= cost < hi)
        self.assertEqual((DATA / "budget_sensitivity_report.json").read_text(),
                         json.dumps(self.output, indent=2, sort_keys=True, default=str) + "\n")

    def test_exact_scaling(self):
        self.assertEqual(rescale(F(3, 7), 703638), F(3, 7))
        self.assertEqual(rescale(F(-3, 7), 0), 0)
        for wrong in (-1, 1.0, True):
            with self.assertRaises(ValueError):
                rescale(1, wrong)
        with self.assertRaises(ValueError):
            rescale(1.0, 703638)
