import json
from fractions import Fraction as F
from pathlib import Path
import random
import unittest

from institutional_lab.noisy_policy_recommendations import solve_noisy_policy_recommendations
from institutional_lab.policy_correlated_equilibria import PROFILES, solve_correlated_policy_game
from institutional_lab.policy_mixed_equilibria import solve_two_policy_game
from validation.noisy_policy_recommendations.assay import build


COORDINATION = {"RR": (3, 3), "RX": (F(5, 4), F(5, 2)),
                "XR": (F(5, 2), F(5, 4)), "XX": (F(27, 4), F(27, 4))}
MATCHING = {"RR": (1, -1), "RX": (-1, 1), "XR": (-1, 1), "XX": (1, -1)}


def points(report):
    return {tuple(F(v["profile_probabilities"][p]) for p in PROFILES)
            for v in report["vertices"]}


def solve(game, a, b):
    return solve_noisy_policy_recommendations(game, hint_accuracy=(a, b))


class NoisyRecommendationTests(unittest.TestCase):
    def setUp(self):
        rng = random.Random(403)
        self.games = [COORDINATION, MATCHING, dict.fromkeys(PROFILES, (0, 0)),
                      *[{p: (rng.randrange(-3, 4), rng.randrange(-3, 4))
                         for p in PROFILES} for _ in range(10)]]

    def test_uninformative_exact_ce_vertex_parity(self):
        for game in self.games:
            self.assertEqual(points(solve(game, F(1, 2), F(1, 2))),
                             points(solve_correlated_policy_game(game)))

    def test_full_information_is_pure_nash_hull_including_empty(self):
        for game in self.games:
            nash = solve_two_policy_game(game)["pure_nash_profiles"]
            self.assertEqual(points(solve(game, 1, 1)),
                             {tuple(F(p == n) for p in PROFILES) for n in nash})

    def test_nested_against_direct_conditional_payoffs(self):
        for game in self.games:
            strong = solve(game, F(5, 6), F(7, 8))
            for w in points(strong):
                self.assertEqual(sum(w), 1)
                self.assertGreaterEqual(min(w), 0)
                for accuracies in [(F(5, 6), F(7, 8)), (F(3, 4), F(1, 2))]:
                    for player in range(2):
                        for action in "RX":
                            for hint in "RX":
                                rows = [(mass * (accuracies[player] if p[1-player] == hint
                                                 else 1-accuracies[player]), p)
                                        for mass, p in zip(w, PROFILES) if p[player] == action]
                                marginal = sum(m for m, _ in rows)
                                if marginal:
                                    obey = sum(m*game[p][player] for m, p in rows)/marginal
                                    flip = sum(m*game[p[:player]+("X" if action == "R" else "R")
                                                      +p[player+1:]][player]
                                               for m, p in rows)/marginal
                                    self.assertGreaterEqual(obey, flip)

    def test_costly_arrivals_sharp_one_sided_maxima(self):
        for q, upper in [(F(1, 2), F(11, 133)), (F(3, 4), F(11, 377)),
                         (F(9, 10), F(11, 1109)), (1, 0)]:
            vertices = points(solve(COORDINATION, q, q))
            self.assertEqual(max(row[1] for row in vertices), upper)
            self.assertEqual(max(row[2] for row in vertices), upper)
            self.assertIn((1, 0, 0, 0), vertices)
            self.assertIn((0, 0, 0, 1), vertices)

    def test_one_sided_hint_does_not_assume_common_information(self):
        # Ruler 0 wants to match; ruler 1 is indifferent. Only disclosure to
        # 0 rules out the mismatched recommendations.
        game = {"RR": (1, 0), "RX": (0, 0), "XR": (0, 0), "XX": (1, 0)}
        self.assertEqual(points(solve(game, 1, F(1, 2))), {(1, 0, 0, 0), (0, 0, 0, 1)})
        self.assertIn((F(1, 2), F(1, 2), 0, 0), points(solve(game, F(1, 2), 1)))
        left = points(solve(COORDINATION, F(3, 4), F(1, 2)))
        right = points(solve(COORDINATION, F(1, 2), F(3, 4)))
        self.assertEqual(left, {(a, c, b, d) for a, b, c, d in right})
        self.assertNotEqual(left, right)

    def test_only_slight_leak_can_make_literal_obedience_impossible(self):
        self.assertEqual(points(solve(MATCHING, F(1, 2), F(1, 2))), {(F(1, 4),)*4})
        for i in range(2):
            q = [F(1, 2), F(1, 2)]
            q[i] += F(1, 1000)
            self.assertFalse(solve(MATCHING, *q)["obedience_feasible"])

    def test_reject_malformed_and_inexact_inputs(self):
        for value in [None, [F(1, 2)], (0.5, 1), (1, False), ("1/2", 1),
                      (F(49, 100), 1), (1, 2), (F(2**128, 2**128+1), 1)]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                solve_noisy_policy_recommendations(COORDINATION, hint_accuracy=value)
        with self.assertRaises(ValueError):
            solve({"RR": (0, 0)}, 1, 1)

    def test_retained_report_is_reproducible(self):
        path = Path("validation/noisy_policy_recommendations/report.json")
        self.assertEqual(path.read_text(), json.dumps(build(), indent=2, sort_keys=True)+"\n")
