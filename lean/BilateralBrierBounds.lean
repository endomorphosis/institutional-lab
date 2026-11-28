import Std

namespace BilateralBrierBounds

def scaledOneHot (realized others scale : Int) : Int :=
  (realized-scale)*(realized-scale) + others

/-- The other coordinates contribute only their sum of squares, for any dimension. -/
theorem scaled_contrast (a b otherA otherB s : Int) :
    scaledOneHot a otherA s - scaledOneHot b otherB s =
    (a*a + otherA) - (b*b + otherB) + 2*s*(b-a) := by
  unfold scaledOneHot
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_assoc, Int.mul_comm s a, Int.mul_comm s b,
    Int.mul_comm (2*s) a, Int.mul_comm (2*s) b]
  have ha : a * (2 * s) = 2 * (a * s) := by
    rw [← Int.mul_assoc, Int.mul_comm a 2, Int.mul_assoc]
  have hb : b * (2 * s) = 2 * (b * s) := by
    rw [← Int.mul_assoc, Int.mul_comm b 2, Int.mul_assoc]
  omega

/-- An ordered transport objective gives an ordered loss numerator at positive scale. -/
theorem positive_scale_preserves_order (lo z hi offset factor : Int)
    (hf : 0 < factor) (hl : lo ≤ z) (hh : z ≤ hi) :
    offset + factor * lo ≤ offset + factor * z ∧
      offset + factor * z ≤ offset + factor * hi := by
  have left := Int.mul_le_mul_of_nonneg_left hl (Int.le_of_lt hf)
  have right := Int.mul_le_mul_of_nonneg_left hh (Int.le_of_lt hf)
  omega

end BilateralBrierBounds
