from copy import deepcopy
from fractions import Fraction
import json
from unittest import TestCase
from unittest.mock import patch

from validation.regime_destination_replication import assay


class RegimeDestinationReplicationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = assay.HERE / "report.json"
        cls.record = json.loads(cls.path.read_bytes())
        cls.forecasts = assay.fit_development()

    def test_full_engine_replay_and_complete_disjoint_coverage(self):
        self.assertEqual(assay.baseline.encode(assay.report()), self.path.read_bytes())
        self.assertEqual(self.record["train_seeds"], list(range(880, 884)))
        self.assertEqual(self.record["test_seeds"], list(range(884, 892)))
        results = self.record["results"]
        self.assertEqual(results["worlds"], 96)
        self.assertEqual(len(results["by_environment_seed"]), 16)
        self.assertEqual(sum(v["endpoint_movers"] for v in results["by_seed"].values()),
                         results["combined"]["endpoint_movers"])
        self.assertEqual(results["combined"]["scores"]["uniform"]["mover_pooled"], "1/2")

    def test_target_changes_score_not_forecast_or_train_order(self):
        cases = deepcopy(self.record["cells"])
        cases[0]["endpoint_matrix"][0][1] += 1
        cases[0]["linked_people"]["changed_site"] += 1
        cases[0]["linked_people"]["founder_not_at_close"] -= 1
        before = {env: assay.forecast_digest(f) for env, f in self.forecasts.items()}
        state = []

        def fit():
            state.append("training")
            return self.forecasts

        def panel(_):
            self.assertEqual(state, ["training"])
            state.append("target")
            return cases

        with patch.object(assay, "fit_development", side_effect=fit), patch.object(
                assay, "run_panel", side_effect=panel):
            changed = assay.report()
        self.assertEqual(changed["forecast_sha256_by_environment"], before)
        self.assertEqual(state, ["training", "target"])
        self.assertEqual(changed["results"]["combined"]["endpoint_movers"],
                         1 + self.record["results"]["combined"]["endpoint_movers"])
        self.assertNotEqual(changed["results"]["combined"]["scores"]["origin_site"],
                            self.record["results"]["combined"]["scores"]["origin_site"])

    def test_panel_refuses_duplicates_incomplete_and_bad_links(self):
        cases = self.record["cells"]
        for pattern, bad in (("duplicate", [*cases, cases[0]]), ("incomplete", cases[1:])):
            with self.subTest(pattern=pattern), self.assertRaisesRegex(ValueError, pattern):
                assay.score_panel(bad, self.forecasts)
        corrupt = deepcopy(cases)
        corrupt[0]["endpoint_matrix"][0][1] += 1
        with self.assertRaisesRegex(ValueError, "linked founder"):
            assay.score_panel(corrupt, self.forecasts)

    def test_score_composition_uses_eligible_mover_counts(self):
        r = self.record["results"]
        total = r["combined"]["endpoint_movers"]
        for method in assay.baseline.METHODS:
            score = sum(Fraction(v["scores"][method]["mover_pooled"]) * v["endpoint_movers"]
                        for v in r["by_seed"].values() if v["endpoint_movers"])
            self.assertEqual(score / total,
                             Fraction(r["combined"]["scores"][method]["mover_pooled"]))
