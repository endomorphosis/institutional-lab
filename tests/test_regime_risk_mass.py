import copy
from fractions import Fraction as F
from hashlib import sha256
import itertools
import json
import subprocess
import sys
import unittest

from validation.regime_risk_mass.assay import SOURCE, SEEDS, TARGETS, build, cells, load_panel, metrics


class RetainedRiskMassTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = SOURCE.read_bytes()
        cls.source = json.loads(data)
        cls.digest = sha256(data).hexdigest()
        cls.targets = {name: load_panel(SOURCE.parent.parent / name / "report.json") for name in TARGETS}
        cls.result = build(cls.source, cls.digest, cls.targets)

    def test_replay_baselines_and_exposure(self):
        repo_report = SOURCE.parent.parent / "regime_risk_mass" / "report.json"
        self.assertEqual(subprocess.check_output([sys.executable, "-m", "validation.regime_risk_mass.assay"]),
                         repo_report.read_bytes())
        scores = self.result["pooled_losses"]["fixed"]
        parent = self.source["by_landmark"]
        self.assertEqual(self.result["exposures"], 1018)
        for name in ("neutral", "refreshed_screened"):
            s = sum(F(r["methods"][name]["four_class_brier"]) * r["exposures"] for r in parent.values())
            self.assertEqual(F(scores[name]), s / 1018)

    def test_direct_brier_witness_for_arbitrary_mass(self):
        mass = F(2, 7), F(1, 7), F(4, 7)
        cross, d, stay = mass
        neutral = (cross / 2, cross / 2, d, stay)
        tilted = (cross * F(3, 4), cross / 4, d, stay)
        for outcome, use_tilt in itertools.product(range(4), range(2)):
            obs = [int(j == outcome) for j in range(4)]
            tilts = tuple(use_tilt * int(k == min(outcome, 2)) for k in range(3))
            vals = metrics(obs, tilts, mass)
            for pred, v in zip((neutral, tilted if use_tilt else neutral), vals[:2]):
                self.assertEqual(sum((p-y)**2 for p, y in zip(pred, obs)), v)

    def test_whole_seed_no_training_leakage(self):
        raw = copy.deepcopy(self.source)
        for row in raw["cells"]:
            if row["seed"] == 896:
                row["rows"]["2"]["outcomes"]["death_before_cross"] += 100
        changed = build(raw, "")
        def training(fold):
            return [s["forecasts"]["by_environment_landmark"]["training_counts"] for s in fold["strata"]]
        self.assertEqual(training(changed["folds"][0]), training(self.result["folds"][0]))
        self.assertNotEqual(training(changed["folds"][1]), training(self.result["folds"][1]))

    def test_training_probabilities_and_direction(self):
        self.assertEqual([f["held_out_seed"] for f in self.result["folds"]], list(SEEDS))
        for f in self.result["folds"]:
            for s in f["strata"]:
                for pred in s["forecasts"].values():
                    p = list(map(F, pred["mass"].values()))
                    self.assertEqual(sum(p), 1)
                    self.assertTrue(all(v > 0 for v in p))
            for a in f["pooled_losses"].values():
                self.assertLess(F(a["refreshed_screened"]), F(a["neutral"]))
        scores = self.result["pooled_losses"]
        self.assertLess(F(scores["by_landmark"]["refreshed_screened"]), F(scores["fixed"]["refreshed_screened"]))
        fold = self.result["folds"][2]["pooled_losses"]
        self.assertGreater(F(fold["by_landmark"]["refreshed_screened"]), F(fold["fixed"]["refreshed_screened"]))

    def test_retained_targets_never_train_and_ecology_split_reverses(self):
        targets = self.result["retained_targets"]
        for name, panel in targets.items():
            self.assertEqual([f["held_out_seed"] for f in panel["folds"]], list(TARGETS[name][1]))
            row = panel["pooled_losses"]
            self.assertLess(F(row["by_landmark"]["refreshed_screened"]), F(row["fixed"]["refreshed_screened"]))
            self.assertLess(F(row["by_landmark"]["refreshed_screened"]),
                            F(row["by_environment_landmark"]["refreshed_screened"]))
        first, second = targets["regime_crossing_incidence"], targets["regime_crossing_timing"]
        self.assertEqual((first["exposures"], second["exposures"]), (1175, 1216))
        f903 = first["folds"][-1]["pooled_losses"]["by_landmark"]
        self.assertGreater(F(f903["refreshed_screened"]), F(f903["neutral"]))
        raw = copy.deepcopy(self.targets)
        raw["regime_crossing_incidence"][0]["cells"][0]["rows"]["2"]["outcomes"]["death_before_cross"] += 100
        changed = build(self.source, self.digest, raw)["retained_targets"]["regime_crossing_incidence"]
        def training(panel):
            return [s["forecasts"]["by_landmark"]["training_counts"] for f in panel["folds"] for s in f["strata"]]
        self.assertEqual(training(first), training(changed))
        self.assertNotEqual(first["pooled_losses"], changed["pooled_losses"])
        self.assertEqual(second, build(self.source, self.digest, raw)["retained_targets"]["regime_crossing_timing"])
        raw["regime_crossing_incidence"][0]["development_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "lineage"):
            build(self.source, self.digest, raw)

    def test_missing_duplicates_and_invalid_tilts_fail_closed(self):
        for which in range(3):
            raw = copy.deepcopy(self.source)
            if which == 0:
                raw["cells"].pop()
            elif which == 1:
                raw["cells"].append(raw["cells"][0])
            else:
                raw["cells"][0]["rows"]["2"]["tilts"]["refreshed_screened"]["hit"] += 1000
            with self.assertRaises(ValueError):
                cells(raw)


if __name__ == "__main__":
    unittest.main()
