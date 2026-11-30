from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition
from institutional_lab.portfolio_policy_competition import compute
from validation.bilateral_policy_competition.run_checks import residents
from validation.portfolio_policy_competition.assay import build


def game(inbound=4, extraction=3, cross=(0, 0), local=(F(1, 2), F(1, 2)), **kwargs):
    return compute(residents(inbound), admission_slots=(1, 1), extraction_gains=(extraction, extraction),
                   rival_shares=cross, local_shares=local, **kwargs)


class PortfolioCompetitionTests(unittest.TestCase):
    def test_no_cross_claim_matches_direct_owner_game(self):
        base = evaluate_bilateral_competition(residents(-4), admission_slots=(1, 1),
            extraction_gains=(3, 3), exposures=(F(1, 2), F(1, 2)), policy_biases=(F(7, 3), -1))
        variant = game(-4, policy_biases=(F(7, 3), -1))
        for key, r in base["outcomes"].items():
            v = variant["outcomes"][key]
            self.assertEqual(v["controller_payoffs"], r["owner_payoffs"])
            for field in ("resident_net_utilities", "final_jurisdiction"):
                self.assertEqual(v[field], r[field])
        self.assertEqual(variant["nash_set"]["pure_nash_profiles"], base["pure_nash_profiles"])

    def test_threshold_preserves_all_exact_mixtures_and_one_sided_switch(self):
        for level, expected in ((0, ["RR"]), (F(1, 8), []), (F(1, 4), ["XX"])):
            result = game(cross=(level, level))
            self.assertEqual(result["strict_pure_profiles"], expected)
            expected_gain = str(4*level-F(1, 2))
            self.assertEqual(result["nash_set"]["deviation_endpoints"],
                [{"against_R": expected_gain, "against_X": expected_gain}]*2)
            if level == F(1, 8):
                self.assertEqual(len(result["nash_set"]["equilibrium_cells"]), 9)
                self.assertTrue(result["nash_set"]["has_continuum"])
        self.assertEqual(game(cross=(F(1, 2), 0))["strict_pure_profiles"], ["XR"])

    def test_negative_receiving_value_opens_restraint_without_removing_extraction(self):
        r = game(-4, 5, (F(1, 4), F(1, 4)))
        self.assertEqual(r["strict_pure_profiles"], ["RR", "XX"])
        mixed, = [c for c in r["nash_set"]["equilibrium_cells"] if c["supports"] == [["R", "X"]]*2]
        self.assertEqual(mixed["point_outcome"]["extraction_probabilities"], ["1/12", "1/12"])
        self.assertEqual(r["outcomes"]["RR"]["unilateral_deviations"][0], dict(
            alternative="XR", local_receipt_change="1/2", rival_receipt_change="-1",
            private_change="0", gain="-1/2"))

    def test_shares_conserve_by_enterprise_and_are_validated_on_columns(self):
        r = game(-10, cross=(F(1, 2), F(1, 4)), local=(F(2, 3), F(1, 2)))
        self.assertEqual(r["passive_shares"], ["1/12", "0"])
        for o in r["outcomes"].values():
            for i in (0, 1):
                booked = sum(F(o[k][j]) for k, j in (("passive_receipts", i),
                    ("local_controller_receipts", i), ("rival_controller_receipts", 1-i)))
                self.assertEqual(booked, F(o["enterprise_receipts"][i]))
        for cross in ((F(3, 4), 0), (0, -1), (0.1, 0), (True, 0)):
            with self.assertRaises(ValueError):
                game(cross=cross)

    def test_frozen_report(self):
        p = Path(__file__).parents[1]/"validation/portfolio_policy_competition/report.json"
        self.assertEqual(p.read_text(), json.dumps(build(), indent=2, sort_keys=True)+"\n")
