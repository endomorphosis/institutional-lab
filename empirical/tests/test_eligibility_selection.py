import unittest
from fractions import Fraction as Q

from empirical.political_horizons.eligibility_selection import fixed_roster_bounds


class FixedRosterBoundsTest(unittest.TestCase):
    def test_observed_gain_does_not_sign_fixed_roster_effect(self):
        b, p, y0, t = Q(1, 4), Q(3, 4), Q(1, 2), Q(3, 5)
        bound = fixed_roster_bounds(b, p, y0, t)
        self.assertEqual((bound.lower_effect, bound.upper_effect), (Q(-3, 10), Q(11, 30)))
        self.assertEqual(bound.lower_eligible_rates, (Q(4, 5), Q(0)))
        self.assertEqual(bound.upper_eligible_rates, (Q(7, 15), Q(1)))

        # Composition alone; eligibility alone; and a fixed-roster loss.
        for off, on, effect in [
            ((Q(13, 20), Q(9, 20)), (Q(13, 20), Q(9, 20)), 0),
            ((y0, y0), (t, t), Q(1, 10)),
            ((y0, y0), bound.lower_eligible_rates, Q(-3, 10)),
        ]:
            self.assertEqual(b * off[0] + (1 - b) * off[1], y0)
            self.assertEqual(p * on[0] + (1 - p) * on[1], t)
            self.assertEqual(b * on[0] + (1 - b) * on[1] - y0, effect)

    def test_equal_mix_collapses_and_outer_baseline_weights_work(self):
        for b in (Q(0), Q(1, 2), Q(1)):
            bound = fixed_roster_bounds(b, Q(1, 2), Q(1, 2), Q(5, 8))
            want = (Q(1, 8),) * 2 if b == Q(1, 2) else (Q(-1, 4), Q(1, 2))
            self.assertEqual((bound.lower_effect, bound.upper_effect), want)

    def test_extreme_observed_outcome_leaves_no_within_group_variation(self):
        for t in (0, 1):
            bound = fixed_roster_bounds(Q(1, 5), Q(4, 5), Q(1, 3), t)
            self.assertEqual((bound.lower_effect, bound.upper_effect), (t - Q(1, 3),) * 2)
            self.assertEqual(bound.lower_eligible_rates, (t, t))
            self.assertEqual(bound.upper_eligible_rates, (t, t))

    def test_small_integer_populations_match_independent_enumeration(self):
        cap = 2
        for n in range(2, 7):
            for p in range(1, n):
                for b in range(n + 1):
                    for t in range(cap * n + 1):
                        # Enumerate feasible stratum totals, then compute means
                        # from cell values directly, without the affine formula.
                        possible = []
                        y0 = Q(2, 5)
                        for high in range(p * cap + 1):
                            for low in range((n - p) * cap + 1):
                                if high + low == t:
                                    rates = (Q(high, p * cap), Q(low, (n - p) * cap))
                                    effect = Q(b, n) * rates[0] + Q(n - b, n) * rates[1] - y0
                                    possible.append((effect, rates))
                        bound = fixed_roster_bounds(Q(b, n), Q(p, n), y0, Q(t, n * cap))
                        effects = [effect for effect, _ in possible]
                        self.assertEqual(
                            (bound.lower_effect, bound.upper_effect), (min(effects), max(effects))
                        )
                        self.assertIn((bound.lower_effect, bound.lower_eligible_rates), possible)
                        self.assertIn((bound.upper_effect, bound.upper_eligible_rates), possible)

    def test_rejects_unbounded_inexact_and_missing_stratum_inputs(self):
        for b, p, y0, t in [
            (0, 0, 0, 0), (0, 1, 0, 0), (2, Q(1, 2), 0, 0),
            (0, Q(1, 2), -1, 0), (0, Q(1, 2), 0, Q(5, 4)),
        ]:
            with self.assertRaises(ValueError):
                fixed_roster_bounds(b, p, y0, t)
        for bad in (0.5, True, "1/2"):
            with self.assertRaises(TypeError):
                fixed_roster_bounds(0, bad, 0, 0)


if __name__ == "__main__":
    unittest.main()
