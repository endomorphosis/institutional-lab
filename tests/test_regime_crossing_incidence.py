from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import json
import unittest
from unittest.mock import patch

from validation.regime_crossing_incidence import assay


class CrossingIncidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (assay.HERE / "report.json").read_bytes()
        cls.d = json.loads(cls.raw)

    def test_development_frozen_fractions_and_hash_guard(self):
        frozen = assay.training_forecasts()
        self.assertEqual(frozen, assay.FROZEN)
        self.assertEqual(frozen["2"]["screened_split"], {"off": "23/232", "on": "75/88"})
        self.assertEqual(frozen["3"]["screened_split"], {"off": "3/103", "on": "20/31"})
        with patch.object(assay, "TRAINING_SHA256", "0"*64), self.assertRaisesRegex(
                ValueError, "archive hash"):
            assay.training_forecasts()

    def test_binary_loss_matches_individual_squared_error(self):
        for n, k, num in product(range(6), range(6), range(8)):
            if k > n:
                continue
            p = F(num, 7)
            raw = [1] * k + [0] * (n-k)
            self.assertEqual(sum((y-p)**2 for y in raw), assay.binary_total(n, k, p))
        empty = assay.score([], assay.FROZEN["2"])
        self.assertIsNone(empty["methods"]["screened_split"]["binary_brier"])

    def test_target_change_cannot_refit_probabilities_and_invalid_panels_fail(self):
        rows = deepcopy(self.d["cells"])
        outcomes = rows[0]["rows"]["2"]["outcomes"]
        outcomes["cross_first_option"] += 1
        order = []
        fit = assay.training_forecasts()

        def train():
            order.append("fit")
            return fit

        def targets(seeds):
            self.assertEqual(order, ["fit"])
            self.assertEqual(seeds, assay.TARGET_SEEDS)
            order.append("score")
            return rows

        with patch.object(assay, "training_forecasts", side_effect=train), patch.object(
                assay.risk, "simulate_panel", side_effect=targets):
            revised = assay.report()
        self.assertEqual(order, ["fit", "score"])
        self.assertEqual(revised["forecast_sha256"], self.d["forecast_sha256"])
        self.assertNotEqual(revised["by_landmark"]["2"], self.d["by_landmark"]["2"])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            assay.evaluate(rows[1:], fit)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assay.evaluate(rows+[rows[0]], fit)

    def test_fresh_replay_and_per_bin_coverage(self):
        self.assertEqual(assay.risk.base.encode(assay.report()), self.raw)
        self.assertEqual(self.d["worlds"], 48)
        self.assertEqual(self.d["test_seeds"], [900, 901, 902, 903])
        self.assertTrue(set(self.d["test_seeds"]).isdisjoint(self.d["training_seeds"]))
        for row in self.d["by_landmark"].values():
            for method in row["methods"].values():
                b = method["bins"].values()
                self.assertEqual(sum(v["exposures"] for v in b), row["exposures"])
                self.assertEqual(sum(v["crossings"] for v in b),
                                 sum(row["outcomes"][k] for k in assay.risk.OUTCOMES[:2]))
