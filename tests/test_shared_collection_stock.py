from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest

from validation.shared_collection_stock import assay


class SharedCollectionStockTests(unittest.TestCase):
    def test_report_replays_and_distinguishes_signs(self):
        actual = json.loads(json.dumps(assay.report()))
        rendered = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(actual, rendered)
        focal = rendered["stocks"]["8"]
        self.assertEqual(focal["collections_by_outcome"], [0, 6, 6, 8])
        self.assertEqual(focal["most_deterrence"]["advantage_from_diversion"], "-2")
        self.assertEqual(focal["least_deterrence"]["advantage_from_diversion"], "1")
        self.assertEqual(focal["independence_diagnostic"]["advantage_from_diversion"], "-1/4")
        self.assertEqual(focal["ignoring_joint_shortfall_advantage"], "-1")

    def test_bruteforce_binary_notice_profiles_and_monotonic_couplings(self):
        masks = tuple(product((False, True), repeat=4))
        comply = [(a, b) for a in masks for b in masks if sum(a) == sum(b) == 1]
        divert = [(a, b) for a in masks for b in masks if sum(a) == sum(b) == 2]
        pairs = [(a, b) for a in comply for b in divert]
        monotone = [(a, b) for a, b in pairs
                    if all(x <= y for cm, dm in zip(a, b) for x, y in zip(cm, dm))]
        for k, result in assay.report()["stocks"].items():
            def collection(profile):
                return Fraction(sum(min(k, a*6 + b*6) for a, b in zip(*profile)), 4)

            def margins(matrix):
                return [2 - (collection(d) - collection(c)) for c, d in matrix]

            general, paired = margins(pairs), margins(monotone)
            self.assertEqual(min(general), Fraction(result["most_deterrence"]["advantage_from_diversion"]))
            self.assertEqual(max(general), Fraction(result["least_deterrence"]["advantage_from_diversion"]))
            bound = result["notice_monotone_paired"]
            self.assertEqual(min(paired), Fraction(bound["minimum_advantage"]["advantage_from_diversion"]))
            self.assertEqual(max(paired), Fraction(bound["maximum_advantage"]["advantage_from_diversion"]))

    def test_probabilities_reconcile_at_unequal_margins(self):
        for a, b in product((Fraction(n, 10) for n in range(11)), repeat=2):
            lo, hi = assay.overlap_limits(a, b)
            for q in (lo, hi, (lo + hi) / 2):
                weights = assay.joint_law(a, b, q)
                self.assertTrue(all(w >= 0 for w in weights))
                self.assertEqual(sum(weights), 1)
                self.assertEqual(weights[1] + weights[3], a)
                self.assertEqual(weights[2] + weights[3], b)
            for q in (lo - Fraction(1, 100), hi + Fraction(1, 100)):
                with self.assertRaises(ValueError):
                    assay.joint_law(a, b, q)

    def test_no_clipping_and_exact_robust_threshold(self):
        for k in range(6, 18):
            r = assay.calculate(k, assay.CLAIM, assay.GAIN, assay.COMPLY, assay.DIVERT)
            self.assertEqual(Fraction(r["least_deterrence"]["advantage_from_diversion"]) < 0, k > 10)
            if k >= 12:
                self.assertEqual(r["double_count_correction"], 0)
                for name in ("most_deterrence", "least_deterrence", "independence_diagnostic"):
                    self.assertEqual(r[name]["advantage_from_diversion"], "-1")

    def test_guards_and_zero_stock(self):
        self.assertEqual(assay.collections(0, (6, 6)), (0, 0, 0, 0))
        with self.assertRaises(ValueError):
            assay.collections(-1, (6, 6))
        with self.assertRaises(ValueError):
            assay.collections(8, (True, 6))
        with self.assertRaises(ValueError):
            assay.overlap_limits(0.5, Fraction(1, 4))
        with self.assertRaises(ValueError):
            assay.calculate(8, (6, 6), -1, assay.COMPLY, assay.DIVERT)
