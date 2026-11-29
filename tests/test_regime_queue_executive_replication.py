import json
from pathlib import Path
import unittest

from validation.regime_queue_executive_replication import assay


class QueueExecutiveReplicationTests(unittest.TestCase):
    def test_seed_rule_and_known_copy(self):
        self.assertEqual(assay.replication_seeds(), (
            2802415254, 3505892969, 1139087093, 3216774569, 3527012072, 828307814,
            2187356909, 1354412616,
        ))
        self.assertFalse(set(assay.replication_seeds()) & set(assay.factorial.reversal.forecast.TARGET_SEEDS))

    def test_omission_sign_requires_strict_inequality(self):
        self.assertFalse(assay.deletion([3, 1, -1])["all_omit_one_positive"])
        self.assertTrue(assay.deletion([1, 3, 4])["all_omit_one_positive"])
        self.assertFalse(assay.deletion([-3, 1, -1])["all_omit_one_negative"])
        self.assertTrue(assay.deletion([-1, -3, -4])["all_omit_one_negative"])
        with self.assertRaises(ValueError):
            assay.deletion([])

    def test_report_covers_frozen_design_and_tracks_exposures(self):
        data = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        cells = data["cells"]
        design = {(e, s, tuple(p)) for e in assay.RISK.base.ENVIRONMENTS
                  for s in assay.replication_seeds() for p in assay.RISK.base.PLACEMENTS}
        self.assertEqual(len(cells), data["worlds"])
        self.assertEqual({(c["environment"], c["seed"], tuple(c["placement"])) for c in cells}, design)
        self.assertEqual(len(design), len(cells))
        self.assertEqual(sum(c["exposure"] for c in cells), data["exposure"])
        self.assertEqual(assay.factorial.summarize(c["outcomes"] for c in cells), data["total"])
        for c in cells:
            for out in c["outcomes"].values():
                self.assertEqual(sum(out[k] for k in assay.factorial.reversal.STATES), c["exposure"])
            self.assertEqual(c["order_sha256"]["live_baseline"], c["order_sha256"]["opening_baseline"])
            self.assertEqual(c["order_sha256"]["live_reverse"], c["order_sha256"]["opening_reverse"])

    def test_seed_deletions_agree_with_explicit_drop_each_block(self):
        data = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        by_seed = data["by_seed"].values()
        for name, actual in data["sign_diagnostics"].items():
            deltas = [a["crossing_count_interaction"] if name == "interaction"
                      else a["contrasts"][name]["net"] for a in by_seed]
            retained = [sum(deltas[:i] + deltas[i+1:]) for i in range(len(deltas))]
            self.assertEqual((min(retained), max(retained)),
                             (actual["omit_one_min"], actual["omit_one_max"]))
            self.assertEqual(all(x > 0 for x in retained), actual["all_omit_one_positive"])
            self.assertEqual(all(x < 0 for x in retained), actual["all_omit_one_negative"])
