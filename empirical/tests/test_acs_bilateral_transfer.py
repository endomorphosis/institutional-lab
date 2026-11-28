from fractions import Fraction
from hashlib import sha256
import json
from unittest import TestCase

from validation.acs_bilateral_transfer import assay


class ACSBilateralTransfer(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = (assay.ROOT / "routes_2023.csv").read_bytes()

    def test_exact_largest_remainders_and_ties(self):
        self.assertEqual(assay.apportion({"03": 1, "02": 1, "01": 1, "04": 0}, 2),
                         {"03": 0, "02": 1, "01": 1, "04": 0})
        for weights, scale in (({"a": True}, 1), ({"a": 0}, 1), ({"a": -1}, 1),
                               ({"a": 1}, 0), ({"a": 1}, True)):
            with self.assertRaisesRegex(ValueError, "weight vector"):
                assay.apportion(weights, scale)

    def test_training_orientation_and_inbound_weights(self):
        self.assertEqual(sha256(self.train).hexdigest(), assay.TRAINING_SHA256)
        cells, out, inc = assay.training_counts(self.train)
        self.assertEqual((out["41"], inc["41"]), (131403, 125246))
        self.assertEqual((cells["41", "53"], cells["53", "41"]), (29960, 22169))
        a, b = assay.predictions(self.train)
        for forecast in (a, b):
            self.assertEqual(forecast.keys(), cells.keys())
            for i in out:
                self.assertEqual(sum(n for (o, _), n in forecast.items() if o == i), assay.SCALE)
        for observed_or_weight, denominator, actual in (
            (cells["41", "53"], out["41"], a["41", "53"]),
            (inc["53"], sum(inc.values()) - inc["41"], b["41", "53"]),
        ):
            self.assertLess(abs(Fraction(actual, assay.SCALE) -
                                Fraction(observed_or_weight, denominator)), Fraction(1, assay.SCALE))
        self.assertTrue(all(a[p] == 0 for p, n in cells.items() if n == 0))

    def test_training_refuses_new_suppression(self):
        line = next(row for row in self.train.splitlines() if b",published," in row)
        replacement = line.split(b",published,")[0] + b",suppressed,,"
        with self.assertRaisesRegex(ValueError, "fully reported"):
            assay.training_counts(self.train.replace(line, replacement, 1))

    def test_exact_transfer_report(self):
        result = assay.build_report()
        self.assertEqual(result, json.loads((assay.ROOT / "report.json").read_bytes()))
        self.assertEqual(result["training"]["published_zero_routes"], 223)
        self.assertEqual(result["forecast"]["canonical_pair_sha256"],
                         "207c661fa4f360708b39c8a35195a9b465223ba48cf4b2277f65d1ba1abd7165")
        self.assertEqual(result["conditional_pooled_brier_lo_hi"]["persistence_minus_pooled"],
                         ["-26386524840087091/1192934500000000000",
                          "-78847921703261273/3578803500000000000"])
        self.assertTrue(result["persistence_beats_pooled_for_every_completion"])
