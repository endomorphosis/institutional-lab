import Std

namespace J2JScopeShrinkage

/-- On a common integer scale, moving the forecast error x by h
    changes its squared error by the linear cross term plus curvature. -/
theorem square_difference (x h : Int) :
    (x + h) * (x + h) - x * x = h * (x + x + h) := by
  simp only [Int.add_mul, Int.mul_add]
  rw [Int.mul_comm x h]
  omega

/-- A positive scaled blend weight improves a quadratic score exactly
    when its linear-plus-curvature factor is negative. -/
theorem improvement_iff (w scale slope curvature : Int) (hw : 0 < w) :
    w * (scale * slope + w * curvature) < 0 ↔
      scale * slope + w * curvature < 0 := by
  constructor
  · intro h
    by_cases hneg : scale * slope + w * curvature < 0
    · exact hneg
    · have hnonneg : 0 ≤ scale * slope + w * curvature := by omega
      have hm := Int.mul_nonneg (by omega : 0 ≤ w) hnonneg
      omega
  · intro h
    have hm := Int.mul_pos hw (show 0 < -(scale * slope + w * curvature) by omega)
    rw [Int.mul_neg] at hm
    omega

/-- A nonnegative starting slope and curvature rule out a strictly
    better score at every positive weight with a positive scale. -/
theorem nonnegative_slope_no_gain (w scale slope curvature : Int)
    (hw : 0 < w) (hs : 0 ≤ scale) (ha : 0 ≤ slope) (hb : 0 ≤ curvature) :
    0 ≤ w * (scale * slope + w * curvature) := by
  exact Int.mul_nonneg (by omega)
    (Int.add_nonneg (Int.mul_nonneg hs ha) (Int.mul_nonneg (by omega) hb))

end J2JScopeShrinkage
