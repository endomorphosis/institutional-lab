from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.noisy_executive_accountability import assay


class NoisyExecutiveAccountabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = assay.report()
        cls.worlds = cls.report["worlds"]

    def test_report_replays_and_ownership_matches_aligned_payoffs(self):
        path = Path(assay.__file__).with_name("report.json")
        self.assertEqual(json.loads(json.dumps(self.report, default=str)), json.loads(path.read_text()))
        for cell in self.report["cases"]:
            arms = cell["arms"]
            owner, aligned, swapped = (arms[k] for k in
                                       ("ownership", "state_aligned_oversight", "state_swapped_oversight"))
            self.assertEqual(owner["private_optimum"], aligned["private_optimum"])
            self.assertEqual(owner["private_optimum"], swapped["private_optimum"])
            for key in assay.METRICS[:-1]:
                self.assertEqual(owner["optimal_ranges"][key], aligned["optimal_ranges"][key])
            self.assertEqual(aligned["optimal_ranges"]["oversight_cost"],
                             swapped["optimal_ranges"]["oversight_cost"])

    def test_perfect_information_recovers_previous_exact_table(self):
        older_path = Path(assay.prior.__file__).with_name("report.json")
        old = json.loads(older_path.read_text())["arms"]
        new = next(c["arms"] for c in self.report["cases"] if c["gain"] == 500 and c["accuracy"] == 1)
        for before, after in (("residual_ownership", "ownership"),
                              ("same_state_oversight", "state_aligned_oversight"),
                              ("swapped_oversight", "state_swapped_oversight")):
            p, = new[after]["optimal_pure_policies"]
            for a, b in (("extraction_probability", "extraction_rate"),
                         ("mean_resident_loss_per_origin_adult", "resident_loss_per_origin_adult"),
                         ("mean_departure_mass", "mean_departures"),
                         ("mean_oversight_resource_cost", "oversight_cost")):
                self.assertEqual(F(old[before][a]), p[b])

    def test_selective_gap_and_tie_boundaries(self):
        for g in assay.GAINS:
            equality = F(1, 2) + F(abs(g-500), 600)
            boundary = assay.evaluate(self.worlds, equality, g)
            self.assertEqual(len(boundary["optimal_pure_policies"]), 4 if g == 500 else 2)
            q = F(3, 5)
            o = assay.evaluate(self.worlds, q, g)["optimal_pure_policies"]
            s = assay.evaluate(self.worlds, q, g, assay.IMPLEMENTATION["state_swapped_oversight"])["optimal_pure_policies"]
            self.assertEqual(len(o), 1)
            self.assertEqual(len(s), 1)
            self.assertEqual(o[0]["extract_on"], ["tight"])
            self.assertEqual(s[0]["extract_on"], ["roomy"])
            self.assertEqual(o[0]["extraction_rate"], F(1, 2))
            self.assertEqual(s[0]["extraction_rate"], F(1, 2))
            self.assertEqual(o[0]["resident_loss_per_origin_adult"] - s[0]["resident_loss_per_origin_adult"],
                             30*(2*q-1))

    def test_exact_information_contract(self):
        for q in (0.6, F(1, 3), F(4, 3)):
            with self.subTest(q=q), self.assertRaises(ValueError):
                assay.evaluate(self.worlds, q, 500)
