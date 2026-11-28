from fractions import Fraction as F
from itertools import product
import json
import unittest

from validation.regime_migration_risk_set import assay


class RiskSetTests(unittest.TestCase):
    def test_earliest_crossing_competes_with_death(self):
        first = {"living": [[1, 2], [2, 0], [3, 0]],
                 "moves": [{"people": [1], "origin": 0, "destination": 2}]}
        second = {"living": [[3, 0], [4, 1]], "moves": []}
        self.assertEqual(assay.follow(1, 0, [first, second]), ("cross_second_option", 2))
        self.assertEqual(assay.follow(2, 0, [first, second]), ("death_before_cross", None))
        self.assertEqual(assay.follow(3, 0, [first, second]), ("alive_without_cross", None))
        self.assertEqual(assay.follow(4, 0, [first, second]), ("death_before_cross", None))
        with self.assertRaisesRegex(ArithmeticError, "unlogged"):
            assay.follow(3, 1, [first, second])

    def test_all_four_categorical_losses_and_no_risk_guard(self):
        for realized, tilted in product(range(4), (False, True)):
            outcome = assay.OUTCOMES[realized]
            row = {"outcomes": {outcome: 1}, "tilts": {m: {} for m in assay.METHODS}}
            method = "refreshed_screened"
            if tilted:
                key = ("hit", "miss", "noncross", "noncross")[realized]
                row["tilts"][method][key] = 1
            probabilities = (F(3, 16), F(1, 16), F(1, 8), F(5, 8)) if tilted else (
                F(1, 8), F(1, 8), F(1, 8), F(5, 8))
            direct = sum((p-(i == realized))**2 for i, p in enumerate(probabilities))
            self.assertEqual(F(assay.summarize([row])["methods"][method]["four_class_brier"]), direct)
        self.assertIsNone(assay.summarize([])["methods"]["neutral"]["four_class_brier"])

    def test_risk_set_checks_pre_queue_membership(self):
        case = {"founders": [[1, 0], [2, 0], [3, 0]], "trace": [
            {"tick": 1, "living": [[1, 2], [2, 0], [3, 0]], "moves": [
                {"people": [1], "origin": 0, "destination": 2}]},
            {"tick": 2, "living": [[1, 2], [2, 0], [3, 0]], "moves": []},
            {"tick": 3, "living": [[1, 2], [2, 0]], "moves": []},
            {"tick": 4, "living": [[1, 2]], "moves": []},
        ]}
        snapshots = {1: ({1: 0, 2: 0, 3: 0}, {2: (None, 2)}),
                     2: ({2: 0, 3: 0}, {3: (1, None)}),
                     3: ({2: 0}, {})}
        rows = assay.score_case(case, snapshots)
        self.assertEqual(rows["2"]["outcomes"]["death_before_cross"], 1)
        self.assertEqual(rows["2"]["tilts"]["frozen_tick1_screened"]["noncross"], 1)
        self.assertEqual(rows["3"]["outcomes"]["death_before_cross"], 1)
        snapshots[2][0][1] = 2
        with self.assertRaisesRegex(ArithmeticError, "prior crosser"):
            assay.score_case(case, snapshots)

    def test_report_byte_replay_and_panel_totals(self):
        raw = (assay.HERE / "report.json").read_bytes()
        self.assertEqual(assay.base.encode(assay.report()), raw)
        result = json.loads(raw)
        self.assertEqual(result["worlds"], 48)
        self.assertEqual(result["seeds"], [896, 897, 898, 899])
        self.assertEqual(result["landmarks"], [2, 3])
        self.assertEqual(result["followup_inclusive_ticks"], 2)
        for t, group in result["by_landmark"].items():
            self.assertEqual(sum(group["outcomes"].values()), group["exposures"])
            self.assertEqual(sum(v[t]["exposures"] for v in result["by_seed"].values()),
                             group["exposures"])
            self.assertGreater(group["outcomes"]["death_before_cross"], 0)
