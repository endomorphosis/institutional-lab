import Std

namespace ReturnShrinkageSupport

def gain (weight scale slope curvature : Int) : Int :=
  weight * (scale * slope - weight * curvature)

private theorem positive_scale_preserves_order (c a b : Int) (hc : 0 < c) :
    c*a ≤ c*b ↔ a ≤ b := by
  constructor
  · intro h
    by_cases hn : a ≤ b
    · exact hn
    · have hp := Int.mul_pos hc (show 0 < a-b by omega)
      rw [Int.mul_sub] at hp
      omega
  · intro h
    exact Int.mul_le_mul_of_nonneg_left h (by omega)

theorem gain_order_iff_slope_order (w scale a b curvature : Int)
    (hw : 0 < w) (hs : 0 < scale) :
    gain w scale a curvature ≤ gain w scale b curvature ↔ a ≤ b := by
  unfold gain
  rw [positive_scale_preserves_order _ _ _ hw]
  have h : scale * a - w * curvature ≤ scale * b - w * curvature ↔
      scale * a ≤ scale * b := by omega
  rw [h, positive_scale_preserves_order _ _ _ hs]

theorem nonpositive_lower_slope_no_strict_guarantee (w scale a b : Int)
    (hw : 0 ≤ w) (hs : 0 ≤ scale) (ha : a ≤ 0) (hb : 0 ≤ b) :
    gain w scale a b ≤ 0 := by
  unfold gain
  have h1 := Int.mul_nonpos_of_nonneg_of_nonpos hs ha
  have h2 := Int.mul_nonneg hw hb
  exact Int.mul_nonpos_of_nonneg_of_nonpos hw (by omega)

theorem positive_gain_iff (w scale a b : Int) (hw : 0 < w) :
    0 < gain w scale a b ↔ w*b < scale*a := by
  unfold gain
  have h := positive_scale_preserves_order w (scale*a - w*b) 0 hw
  rw [Int.mul_zero] at h
  omega

end ReturnShrinkageSupport
