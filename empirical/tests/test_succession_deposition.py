import unittest
from fractions import Fraction as F

from empirical.succession.deposition import (
    Reign, RecordedEnd, compatible_counts, describe_candidate, display_band, evaluate,
)


class SuccessionDeposition(unittest.TestCase):
    def test_reconstructs_possible_counts_not_unique_counts(self):
        out = evaluate()
        self.assertEqual(sum(out["main_sample_sizes"].values()), 961)
        self.assertEqual(out["authors_count_bounds_conditional_on_rounding"], {
            "primogeniture": (70, 74), "elective_monarchy": (188, 191), "agnatic_seniority": (71, 71),
        })
        self.assertTrue(out["dow_denominators_not_inferred"])
        self.assertEqual(out["descriptive_share_bounds"]["dynasties_of_the_world"]["primogeniture"],
                         (F(15, 200), F(17, 200)))

    def test_rounded_rank_margins(self):
        out = evaluate()
        self.assertTrue(out["rank_holds_in_both_displayed_codings"])
        contrasts = out["alternative_minus_primogeniture_share_bounds"]
        self.assertEqual(contrasts["authors"]["elective_monarchy"], (F(188, 386)-F(74, 451),
                                                                     F(191, 386)-F(70, 451)))
        self.assertEqual(contrasts["dynasties_of_the_world"]["elective_monarchy"],
                         (F(12, 100), F(14, 100)))

    def test_boundaries_and_impossible_rounding(self):
        self.assertEqual(display_band(0), (0, F(1, 200)))
        self.assertEqual(compatible_counts(2, 100), (2, 2))
        self.assertEqual(compatible_counts(200, 50), (99, 101))
        for bad in ((0, 20), (1, 50), (2, 101), (2, True)):
            with self.assertRaises(ValueError):
                compatible_counts(*bad)

    def test_same_aggregate_different_early_deposition(self):
        out = evaluate()["same_aggregate_timing_witness"]
        a, b = out["early"], out["late"]
        for key in ("reigns", "mean_observed_tenure", "recorded_deposition_share"):
            self.assertEqual(a[key], b[key])
        self.assertEqual((a["recorded_deposition_by_horizon_share"],
                          b["recorded_deposition_by_horizon_share"]), (F(1, 2), 0))

    def test_censoring_is_not_a_completed_nondeposition(self):
        r, e = Reign, RecordedEnd
        obs = describe_candidate((r(1, e.RIGHT_CENSORED), r(3, e.RIGHT_CENSORED),
                                  r(2, e.DEPOSITION), r(1, e.NON_DEPOSITION)), horizon=3)
        self.assertEqual(obs["recorded_deposition_share"], F(1, 4))
        self.assertEqual(obs["horizon_deposition_completion_bounds"], (F(1, 4), F(1, 2)))
        self.assertEqual(obs["eventual_deposition_completion_bounds"], (F(1, 4), F(3, 4)))
        for bad in (0, True, -1):
            with self.assertRaises(ValueError):
                r(bad, e.RIGHT_CENSORED)
        with self.assertRaises(TypeError):
            r(2, "peaceful")
