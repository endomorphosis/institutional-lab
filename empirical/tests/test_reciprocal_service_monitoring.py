"""Independent forward probability check and matched perfect-monitor control."""

import unittest
from collections import defaultdict
from fractions import Fraction as F

from validation.reciprocal_service_grace.assay import compare as perfect_compare
from validation.reciprocal_service_monitoring.assay import compare
from validation.reciprocal_service_persistence.assay import BENEFIT, COST


def forward_value(false_flag, refusal_flag, grace, d, honors, horizon):
    """Accumulate explicit donor/recipient paths by state, without Bellman algebra."""
    # -1 is active; positive counters count current and remaining grace dates.
    states = {(-1, True): F(1)}
    total = F(0)
    for date in range(horizon):
        following = defaultdict(F)
        for (periods_left, donor), probability in states.items():
            current_honor = date > 0 or honors
            payoff = (-COST if current_honor else 0) if donor else BENEFIT
            total += d**date * probability * payoff
            if periods_left == -1:
                flag = false_flag if current_honor else refusal_flag
                transitions = ((-1, 1 - flag), (grace, flag))
            else:
                transitions = ((periods_left - 1, F(1)),)
            for new_state, p in transitions:
                if new_state != 0:
                    for role in (False, True):
                        following[new_state, role] += probability * p / 2
        states = following
    live_mass = sum(states.values())
    tail_bound = live_mass * max(COST, BENEFIT) * d**horizon / (1 - d)
    return total, tail_bound


class TestReciprocalServiceMonitoring(unittest.TestCase):
    def test_forward_probabilities(self):
        for f in (0, F(1, 5), F(1, 3), 1):
            for s in (0, F(4, 5), 1):
                for t in (0, 1, 3):
                    for d in (0, F(1, 4), F(1, 2), F(3, 4)):
                        with self.subTest(f=f, s=s, t=t, d=d):
                            result = compare(f, s, t, discount=d)
                            for honor, field in ((True, "honor_value"), (False, "refusal_value")):
                                value, bound = forward_value(f, s, t, F(d), honor, 36)
                                self.assertLessEqual(abs(value - result[field]), bound)

    def test_perfect_monitor_matches_prior_assay(self):
        for t in range(7):
            prior = perfect_compare(F(1, 2), F(1, 2), t)
            current = compare(0, 1, t)
            for label in ("honor_value", "refusal_value", "gain_from_honoring"):
                self.assertEqual(prior[label], current[label])

    def test_lean_score_payoff_bridge(self):
        for den in range(1, 11):
            for false in range(den + 1):
                for refused in range(den + 1):
                    for t in range(5):
                        f, s = F(false, den), F(refused, den)
                        score = 2 * (refused - false) - (2**t) * (den + false)
                        self.assertEqual(
                            compare(f, s, t)["gain_from_honoring"],
                            F(COST * score, (2**t) * (den + false)),
                        )

    def test_exact_crossings(self):
        self.assertEqual(
            [compare(F(1, 5), F(s, 100), 0)["gain_from_honoring"] for s in (79, 80, 81)],
            [F(-190, 3), 0, F(190, 3)],
        )
        self.assertEqual(compare(F(1, 3), 1, 0)["gain_from_honoring"], 0)
        self.assertEqual(compare(1, 1, 5)["gain_from_honoring"], -COST)

    def test_rejects_inexact_or_nonsensical_inputs(self):
        for bad in (F(-1, 2), F(3, 2), False, 0.5, "1/2"):
            for args, kwargs in (
                ((bad, 1, 0), {}),
                ((0, bad, 0), {}),
                ((0, 1, 0), {"discount": bad}),
            ):
                with self.subTest(args=args, kwargs=kwargs), self.assertRaises(ValueError):
                    compare(*args, **kwargs)
        with self.assertRaises(ValueError):
            compare(0, 1, 0, discount=1)
        for bad in (-1, F(1), True, 1.0):
            with self.subTest(grace=bad), self.assertRaises(ValueError):
                compare(0, 1, bad)
