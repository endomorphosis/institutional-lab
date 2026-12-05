import Lean

namespace ConciliationCashBounds

-- a,b are scaled assessed dollars per fixed reported affected count.
-- x,y encode the respective payment fractions over a common positive scale.
def gap (a b x y : Int) : Int := a * x - b * y

theorem within_bounds (a b x y scale : Int)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hx : 0 ≤ x ∧ x ≤ scale)
    (hy : 0 ≤ y ∧ y ≤ scale) :
    -(b * scale) ≤ gap a b x y ∧ gap a b x y ≤ a * scale := by
  have hax := Int.mul_nonneg ha hx.1
  have hby := Int.mul_nonneg hb hy.1
  have haxUpper := Int.mul_le_mul_of_nonneg_left hx.2 ha
  have hbyUpper := Int.mul_le_mul_of_nonneg_left hy.2 hb
  unfold gap
  omega

theorem endpoints (a b scale : Int) :
    gap a b 0 scale = -(b * scale) ∧ gap a b scale 0 = a * scale := by
  simp [gap]

theorem both_full_vs_half (a b scale : Int)
    (full : b * scale < a * scale)
    (half : a * scale < b * (2 * scale)) :
    0 < gap a b scale scale ∧ gap a b scale (2 * scale) < 0 := by
  unfold gap
  omega

end ConciliationCashBounds
