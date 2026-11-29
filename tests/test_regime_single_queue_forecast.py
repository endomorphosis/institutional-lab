from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from validation.regime_single_queue_forecast import assay


class SingleQueueForecastTests(unittest.TestCase):
    def test_frozen_counts_and_add_one_forecast(self):
        freeze = assay.load_freeze()
        self.assertEqual(freeze["counts"]["3"]["stale_screen"], {"off": [547, 9], "on": [29, 3]})
        self.assertEqual(assay.probabilities(freeze), {
            "2": {"baseline": {"all": "61/642"}, "current_screen": {"off": "3/187", "on": "53/83"}},
            "3": {"baseline": {"all": "13/578"}, "stale_screen": {"off": "10/549", "on": "4/31"},
                  "current_screen": {"off": "1/539", "on": "13/41"}},
        })

    def test_digest_catches_changed_target_seed_before_observation(self):
        freeze = assay.load_freeze()
        freeze["target_seeds"][0] = freeze["training_seeds"][0]
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            (home / "freeze.json").write_text(json.dumps(freeze), encoding="utf-8")
            with patch.object(assay, "HERE", home), patch.object(assay.risk, "observed_panel") as observe:
                with self.assertRaisesRegex(ValueError, "digest mismatch"):
                    assay.report()
                observe.assert_not_called()

    def test_stale_bin_follows_only_next_queue_survivors(self):
        earlier, later = assay.timing.empty_bins(), assay.timing.empty_bins()
        earlier["off"].update(exposures=4, current_cross=1, death_before_next_queue=1, next_queue_risk=2)
        earlier["off"]["next"]["on"].update(risk=2, next_cross=1, alive_noncross=1)
        later["on"].update(exposures=2, current_cross=1, next_queue_risk=1)
        later["on"]["next"]["off"].update(risk=1, alive_noncross=1)
        assay.timing.check_landmark_bridge(earlier, later)
        counts = assay.counts([{"2": earlier, "3": later}])
        self.assertEqual(counts["3"]["stale_screen"], {"off": [2, 1], "on": [0, 0]})
        self.assertEqual(counts["3"]["current_screen"], {"off": [0, 0], "on": [2, 1]})
        self.assertEqual(counts["2"]["baseline"], {"all": [4, 1]})

    def test_brier_aggregates_individual_binary_losses(self):
        observed = {"3": {"baseline": {"all": [4, 1]}, "stale_screen": {"off": [4, 1], "on": [0, 0]},
                          "current_screen": {"off": [3, 0], "on": [1, 1]}}}
        frozen = {"3": {"baseline": {"all": "1/3"}, "stale_screen": {"off": "1/4", "on": "1/2"},
                        "current_screen": {"off": "1/10", "on": "1/2"}}}
        result = assay.score(observed, frozen)["3"]
        expected = (sum((F(1, 10)-y)**2 for y in (0, 0, 0))+(F(1, 2)-1)**2)/4
        self.assertEqual(F(result["methods"]["current_screen"]["binary_brier"]), expected)
        self.assertEqual(result["methods"]["current_screen"]["mean_prediction"], "1/5")
        self.assertEqual(F(result["current_minus"]["stale_screen"]), expected-F(3, 16))
        bad = deepcopy(observed)
        bad["3"]["stale_screen"]["off"][0] += 1
        with self.assertRaisesRegex(ValueError, "partition"):
            assay.score(bad, frozen)

    def test_empty_cohort_is_unscorable_not_zero_loss(self):
        empty = assay.counts([])
        scores = assay.score(empty, assay.probabilities(assay.load_freeze()))
        self.assertIsNone(scores["3"]["observed_rate"])
        self.assertIsNone(scores["3"]["current_minus"]["stale_screen"])
        self.assertIsNone(scores["2"]["methods"]["current_screen"]["binary_brier"])


if __name__ == "__main__":
    unittest.main()
