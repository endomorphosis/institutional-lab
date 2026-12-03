from fractions import Fraction
import json
from pathlib import Path
import unittest

from institutional_lab.coalition_enforcement_game import available_actor_actions, terminal_outcome
from institutional_lab.coalition_readiness import MASKS, REFUSE, evaluate_pmf, mask_game, normalize_pmf, report


class CoalitionReadinessTest(unittest.TestCase):
    def test_all_masks_verify_lawful_and_refusal_equilibria(self):
        details = report()["continuations_by_mask"]
        for mask in MASKS:
            row = details[mask]
            ready = mask.count("1")
            with self.subTest(mask=mask):
                self.assertEqual(row["pure_ne"]["comply"], [list(REFUSE)])
                self.assertIn(list(REFUSE), row["pure_ne"]["harm"])
                self.assertEqual(row["lawful_harm_ne_count"], (0, 0, 1, 3)[ready])
                self.assertEqual(row["controllers"]["harm_coordinated"], "lawful" if ready >= 2 else "incumbent")
                self.assertEqual(row["ruler_payoffs"]["harm_coordinated"], "3" if ready >= 2 else "7")
                self.assertEqual(row["ruler_payoffs"]["harm_refusal"], "7")
                self.assertEqual(row["coordinated_harm_operation_spent"], "2" if ready >= 2 else "0")
                game = mask_game(mask)
                for i, actor in enumerate(game.actors):
                    self.assertEqual(actor.available and actor.budget >= actor.operation_cost, mask[i] == "1")
                    self.assertEqual(len(available_actor_actions(game, i)), 3 if mask[i] == "1" else 1)
                for profile in row["pure_ne"]["harm"]:
                    self.assertNotEqual(terminal_outcome(game, "harm", profile).controller, "capture")

    def test_dependence_comparison_preserves_same_marginals_and_changes_choice(self):
        retained = report()["distributions"]
        expected = {
            "sharp_low": ("1/2", "1", "divert"),
            "sharp_high": ("1", "-1", "restrain"),
            "independent": ("20/27", "1/27", "divert"),
            "common_all_or_none": ("2/3", "1/3", "divert"),
        }
        for label, values in expected.items():
            with self.subTest(label=label):
                row = retained[label]
                self.assertEqual(row["ready_marginals"], ["2/3"] * 3)
                coord = row["coordinated_lawful_selection"]
                control = row["always_refuse_equilibrium_control"]
                self.assertEqual((coord["probability_selected_lawful_after_harm"],
                                  coord["expected_diversion_minus_restraint"],
                                  coord["strict_choice_or_tie"]), values)
                self.assertEqual(control["expected_diversion_minus_restraint"], "3")
                self.assertEqual(control["strict_choice_or_tie"], "divert")

    def test_exact_tie_at_same_marginals(self):
        tie = evaluate_pmf({"100": "1/12", "010": "1/12", "001": "1/12", "111": "1/4",
                            "110": "1/6", "101": "1/6", "011": "1/6"})
        self.assertEqual(tie["ready_marginals"], ["2/3"] * 3)
        self.assertEqual(tie["probability_lawful_harm_equilibrium_exists"], "3/4")
        self.assertEqual(tie["coordinated_lawful_selection"]["expected_diversion_minus_restraint"], "0")
        self.assertEqual(tie["coordinated_lawful_selection"]["strict_choice_or_tie"], "tie")
        self.assertEqual(tie["always_refuse_equilibrium_control"]["strict_choice_or_tie"], "divert")

    def test_invalid_pmf_and_masks_refused(self):
        for invalid in ([], {}, {"31": 1}, {"000": 0.5, "111": "1/2"}, {"000": True},
                        {"000": "-1", "111": "2"}, {"000": "2/3"}, {"000": "1/0"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                normalize_pmf(invalid)
        with self.assertRaises(ValueError):
            mask_game("1100")
        self.assertEqual(normalize_pmf({"101": Fraction(1)})["001"], 0)

    def test_deterministic_retained_report(self):
        path = Path(__file__).resolve().parents[1] / "validation/coalition_readiness/report.json"
        self.assertEqual(path.read_text(encoding="utf-8"), json.dumps(report(), indent=2, sort_keys=True) + "\n")
