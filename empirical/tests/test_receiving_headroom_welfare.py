import unittest
from fractions import Fraction as F

from validation.matched_exit_oversight.assay import report as matched
from validation.receiving_headroom_welfare.assay import (
    BASE, SWAP, evaluate, partition_envelope, report,
)


class ReceivingHeadroomWelfareTests(unittest.TestCase):
    def test_every_partition_against_individual_visitor_ledger(self):
        prior = matched()
        for loss in (F(0), F(399), F(400), F(500), F(600), F(601)):
            expected = []
            for b in range(301):
                cap = (b, 300-b)
                actual = evaluate(prior, cap, loss)
                for name, visitors, residents in ((BASE, 50, 190000), (SWAP, 200, 160000)):
                    # Enumerate every arrival rather than the excess-load formula.
                    hosts = [sum((loss for i in range(1, visitors+1) if i > h), F(0))/2 for h in cap]
                    self.assertEqual(actual[name]["mean_host_incumbent_loss"],
                                     dict(zip(("b", "c"), hosts)))
                    self.assertEqual(actual[name]["combined_resident_loss"], residents+sum(hosts))
                    self.assertEqual(actual[name]["oversight_resource_cost_separate"], F(45, 2))
                saved = actual[BASE]["combined_resident_loss"]-actual[SWAP]["combined_resident_loss"]
                if loss == 500:
                    self.assertEqual(saved > 0, 80 < b < 220)
                expected.append(saved)
            answer = partition_envelope(prior, 300, loss)
            self.assertEqual(answer["swap_combined_loss_reduction_bounds"],
                             [min(expected), max(expected)])

    def test_sharp_thresholds_and_examples(self):
        r = report()
        self.assertEqual(r["strict_swap_advantage_all_splits_below_burden"], 400)
        self.assertEqual(r["strict_swap_disadvantage_all_splits_above_burden"], 600)
        self.assertEqual(r["all_splits_at_500"]["swap_additional_overload_bounds"], [50, 75])
        self.assertEqual(r["all_splits_at_500"]["swap_sign_counts"],
                         {"reduces": 139, "ties": 2, "increases": 160})
        for key, benefit in (("balanced", 5000), ("uneven", -7500)):
            a = r["witnesses_at_500"][key]["arms"]
            self.assertEqual(a[BASE]["combined_resident_loss"]-a[SWAP]["combined_resident_loss"], benefit)

    def test_parameters_exact(self):
        prior = matched()
        for args in (((-1, 301), 500), ((False, 300), 500), ((150, 150), 500.0)):
            with self.assertRaises(ValueError):
                evaluate(prior, *args)
