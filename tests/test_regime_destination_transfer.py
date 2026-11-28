from copy import deepcopy
from fractions import Fraction
import json
import unittest

from validation.regime_destination_transfer import assay


class RegimeDestinationTransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = json.loads(assay.SOURCE.read_bytes())["cells"]
        cls.result = assay.report()

    def test_snapshot_and_full_out_of_seed_coverage(self):
        self.assertEqual(assay.encode(self.result),
                         (assay.SOURCE.parent.parent / "regime_destination_transfer"
                          / "report.json").read_bytes())
        self.assertEqual(self.result["combined"]["endpoint_movers"], 475)
        self.assertEqual(self.result["combined"]["movers_by_physical_origin"],
                         {"0": 103, "1": 180, "2": 192})
        self.assertEqual(sum(f["endpoint_movers"] for f in self.result["folds"].values()), 475)
        self.assertEqual(self.result["exit_off"], {"worlds": 48, "endpoint_movers": 0, "score": None})
        for fold in self.result["folds"].values():
            self.assertEqual((fold["training_worlds"], fold["test_worlds"]), (18, 6))
            self.assertEqual(fold["training_seeds"], [s for s in assay.SEEDS if s != fold["test_seed"]])
        scores = self.result["combined"]["scores"]
        self.assertEqual(scores["uniform"], {"mover_pooled": "1/2", "equal_physical_origin": "1/2"})
        self.assertLess(Fraction(scores["origin_site"]["mover_pooled"]), Fraction("0.454"))
        self.assertGreater(Fraction(scores["origin_regime"]["mover_pooled"]), Fraction("0.506"))

    def test_same_seed_excluded_across_all_placements_and_environments(self):
        cells = deepcopy(self.cells)
        for c in cells:
            if c["seed"] == 881 and c["exit_enabled"]:
                c["endpoint_matrix"][0][1] += 100
                c["people"]["changed_site"] += 100
        new = assay.evaluate(cells)["folds"]
        old = self.result["folds"]
        for env in assay.ENVIRONMENTS:
            a, b = old[f"{env}/881"], new[f"{env}/881"]
            self.assertEqual(a["forecast_sha256"], b["forecast_sha256"])
            self.assertEqual(b["endpoint_movers"] - a["endpoint_movers"], 600)
            self.assertNotEqual(a["scores"]["origin_site"], b["scores"]["origin_site"])
            self.assertNotEqual(old[f"{env}/880"]["forecast_sha256"], new[f"{env}/880"]["forecast_sha256"])

    def test_pooled_support_and_opening_regime_relabeling(self):
        p = assay.REGIMES
        matrix = [[98, 8, 0], [0, 97, 2], [0, 4, 96]]
        f = assay.fit([{"placement": p, "endpoint_matrix": matrix}])
        self.assertEqual(f["pooled_inbound_site", p, 0, 1], Fraction(13, 16))
        self.assertEqual(f["origin_site", p, 0, 1], Fraction(9, 10))
        self.assertEqual(f["origin_regime", p, 0, 1], Fraction(9, 10))
        swapped = (p[0], p[2], p[1])
        self.assertEqual(f["origin_regime", swapped, 0, 2], Fraction(9, 10))
        self.assertEqual(f["origin_site", swapped, 0, 2], Fraction(1, 10))
        self.assertEqual(assay.brier_for_outcome(f, "origin_site", p, 0, 2), Fraction(81, 50))
        self.assertTrue(all(i != j for _, _, i, j in f))

    def test_unsupported_estimands_and_incomplete_panel_are_not_silently_reweighted(self):
        summary = assay.summarize([assay.fold_by_origin([], assay.fit([]))])
        self.assertIsNone(summary["scores"]["uniform"]["mover_pooled"])
        self.assertIsNone(summary["scores"]["uniform"]["equal_physical_origin"])
        row = {"placement": assay.REGIMES, "endpoint_matrix": [[0, 1, 0], [0, 0, 0], [0, 0, 0]]}
        one = assay.summarize([assay.fold_by_origin([row], assay.fit([]))])
        self.assertEqual(one["scores"]["origin_site"]["mover_pooled"], "1/2")
        self.assertIsNone(one["scores"]["origin_site"]["equal_physical_origin"])
        with self.assertRaisesRegex(ValueError, "incomplete"):
            assay.evaluate(self.cells[:-1])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assay.evaluate(self.cells + self.cells[:1])
