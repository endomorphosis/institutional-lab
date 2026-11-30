from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.asymmetric_executive_signal import assay


class AsymmetricExecutiveSignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = assay.report()
        cls.worlds = cls.archive["worlds"]

    def test_exact_replay_and_sharp_witnesses(self):
        saved = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(json.loads(json.dumps(self.archive, default=str)), saved)
        self.assertEqual(self.archive["reversal_possible_below"], F(73, 76))
        for row in self.archive["cases"]:
            q = row["overall_accuracy"]
            lo, hi = row["sharp_loss_gap_bounds"]
            self.assertEqual((lo, hi), (760*q-730, 670-640*q))
            for name, bound in (("min", lo), ("max", hi)):
                self.assertEqual(row["witnesses"][name]["owner_minus_swapped_loss"], bound)

    def test_full_fraction_grid_agrees_with_independent_closed_forms(self):
        for t in map(lambda i: F(i, 12), range(13)):
            for r in map(lambda i: F(i, 12), range(13)):
                q = (t+r)/2
                if q <= F(1, 2):
                    continue
                result = assay.compare(self.worlds, q, t)
                a = result["arms"]
                o, v, s = (a[k] for k in ("ownership", "aligned_oversight", "swapped_oversight"))
                self.assertEqual(o["private_surplus"], 150*(t+r-1))
                self.assertEqual(o["private_surplus"], s["private_surplus"])
                self.assertEqual(o["extraction_rate"], (1+t-r)/2)
                self.assertEqual(s["extraction_rate"], 1-o["extraction_rate"])
                self.assertEqual(o["origin_loss_per_adult"], 190*t+160*(1-r))
                self.assertEqual(v["origin_loss_per_adult"], o["origin_loss_per_adult"])
                self.assertEqual(s["origin_loss_per_adult"], 190*(1-t)+160*r)
                self.assertEqual(v["oversight_resource_cost"]-s["oversight_resource_cost"],
                                 F(25, 2)*(t-r))

    def test_held_accuracy_can_reverse_resident_ranking(self):
        rows = self.archive["cases"]
        witnesses = next(r["witnesses"] for r in rows if r["overall_accuracy"] == F(3, 4))
        self.assertEqual([witnesses[k]["owner_minus_swapped_loss"] for k in ("min", "symmetric", "max")],
                         [-160, 15, 190])
        self.assertEqual([witnesses[k]["owner_minus_swapped_extraction"] for k in ("min", "symmetric", "max")],
                         [F(-1, 2), 0, F(1, 2)])
        boundary = next(r for r in rows if r["overall_accuracy"] == F(73, 76))
        self.assertEqual(boundary["sharp_loss_gap_bounds"][0], 0)

    def test_rejects_ties_and_invalid_classifiers(self):
        for q, t in ((F(1, 2), F(1, 2)), (F(3, 4), F(1, 4)), (0.75, F(3, 4))):
            with self.subTest(q=q, t=t), self.assertRaises(ValueError):
                assay.compare(self.worlds, q, t)
