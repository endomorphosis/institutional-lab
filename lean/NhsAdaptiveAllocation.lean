import Lean

namespace NhsAdaptiveAllocation

theorem feedback_weakly_dominates_fixed (afterHit0 afterHit1 afterMiss0 afterMiss1 : Int)
    (wHit wMiss : Int) (hitNonnegative : 0 ≤ wHit) (missNonnegative : 0 ≤ wMiss) :
    max (wHit * afterHit0 + wMiss * afterMiss0) (wHit * afterHit1 + wMiss * afterMiss1)
      ≤ wHit * max afterHit0 afterHit1 + wMiss * max afterMiss0 afterMiss1 := by
  apply Int.max_le.mpr
  constructor
  · have hh := Int.mul_le_mul_of_nonneg_left (Int.le_max_left afterHit0 afterHit1) hitNonnegative
    have hm := Int.mul_le_mul_of_nonneg_left (Int.le_max_left afterMiss0 afterMiss1) missNonnegative
    omega
  · have hh := Int.mul_le_mul_of_nonneg_left (Int.le_max_right afterHit0 afterHit1) hitNonnegative
    have hm := Int.mul_le_mul_of_nonneg_left (Int.le_max_right afterMiss0 afterMiss1) missNonnegative
    omega

theorem strict_crossing_with_positive_weights (h0 h1 m0 m1 wh wm : Int)
    (hs : h0 < h1) (ms : m1 < m0) (hw : 0 < wh) (mw : 0 < wm) :
    max (wh*h0 + wm*m0) (wh*h1 + wm*m1) < wh*h1 + wm*m0 := by
  have hh := Int.mul_lt_mul_of_pos_left hs hw
  have hm := Int.mul_lt_mul_of_pos_left ms mw
  cases Int.le_total (wh*h0 + wm*m0) (wh*h1 + wm*m1) with
  | inl le => rw [Int.max_eq_right le]; omega
  | inr le => rw [Int.max_eq_left le]; omega

theorem same_known_rates_no_two_action_reallocation_gain (rate wHit wMiss : Int) :
    wHit * max rate rate + wMiss * max rate rate = wHit * rate + wMiss * rate := by simp

theorem known_finite_two_action_exact_scaled :
    (39 : Int) + 13 + 27 = 79 ∧ 79 - 78 = 1 := by decide

theorem one_action_feedback_no_earlier_observation (x y : Int) :
    max x y = if x < y then y else x := by
  by_cases h : x < y
  · rw [if_pos h, Int.max_eq_right (by omega)]
  · rw [if_neg h, Int.max_eq_left (by omega)]

end NhsAdaptiveAllocation
