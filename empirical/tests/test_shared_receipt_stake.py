from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.shared_receipt_stake import assay as a


class SharedReceiptStakeTest(unittest.TestCase):
    def test_four_cell_laws_against_integer_table_enumeration(self):
        n = 10
        feasible = {}
        for j, c_only, e_only, neither in product(range(n + 1), repeat=4):
            if j + c_only + e_only + neither == n:
                feasible.setdefault((j + c_only, j + e_only), []).append(j)
        for (c, e), js in feasible.items():
            lo, hi = a.overlap_range(F(c, n), F(e, n))
            self.assertEqual((lo, hi), (F(min(js), n), F(max(js), n)))
            for j in js:
                masses = a.outcome_masses(F(c, n), F(e, n), F(j, n))
                self.assertEqual(sum(masses.values()), 1)
                self.assertTrue(all(x >= 0 for x in masses.values()))
                self.assertEqual(masses[True, False] + masses[True, True], F(c, n))
                self.assertEqual(masses[False, True] + masses[True, True], F(e, n))

    def test_receipts_after_removal_are_not_incumbent_loss_twice(self):
        # On these paths removal and exit always coincide.
        full_stake = a.evaluate("2/5", "2/5", "2/5", (1, 1))
        self.assertEqual(full_stake["incumbent_total_loss"], F("8/5"))
        self.assertEqual(full_stake["source_receipt_shift"], F("8/5"))
        self.assertEqual(full_stake["exit_loss_of_incumbent_if_retained"], 0)
        self.assertEqual(full_stake["double_count_if_treated_as_separate"], F("8/5"))
        one = a.evaluate("2/5", "2/5", "1/5", (1, 0))
        self.assertEqual(one["incumbent_total_loss"], 2)
        self.assertEqual(one["double_count_if_treated_as_separate"], F("2/5"))

    def test_same_marginals_and_source_shift_opposite_choices(self):
        report = a.report()
        together, apart = report["coincident"], report["disjoint"]
        for action in ("lawful", "fragmented"):
            for field in ("removal_loss", "source_receipt_shift"):
                self.assertEqual(together[action][field], apart[action][field])
        self.assertEqual(together["split_advantage"], F("11/10"))
        self.assertEqual(apart["split_advantage"], F("-3/10"))
        self.assertEqual(together["additive_counterfactual"], apart["additive_counterfactual"])
        self.assertEqual(report["independent"]["split_advantage"], F("33/100"))
        self.assertEqual(report["full_destinations_control"], [F("11/10")] * 2)

    def test_sharp_bounds_over_matched_integer_overlap_grid(self):
        values = [a.pairing(F(l, 20), F(f, 20))["split_advantage"]
                  for l, f in product(range(2), range(9))]
        self.assertEqual([min(values), max(values)], a.report()["sharp_advantage_bounds"])
        self.assertEqual([min(values), max(values)], [F("-1/2"), F("13/10")])

    def test_impossible_models_rejected_and_report_reproducible(self):
        with self.assertRaises(ValueError):
            a.outcome_masses("4/5", "4/5", "1/2")
        with self.assertRaises(ValueError):
            a.evaluate(1, 1, 1, (1, 1), stake=3)
        path = Path(a.__file__).with_name("report.json")
        self.assertEqual(path.read_text(), json.dumps(a.report(), default=str, indent=2, sort_keys=True) + "\n")
