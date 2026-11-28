import Std

namespace DestinationSmoothing

/-- At two destinations, add-one counts give strictly interior probabilities
and conserve the denominator. This does not assert a predictive advantage. -/
theorem binary_support (x y : Nat) :
    0 < x+1 ∧ x+1 < x+y+2 ∧ 0 < y+1 ∧ y+1 < x+y+2 ∧
      (x+1)+(y+1) = x+y+2 := by
  omega

/-- With a common positive denominator, the sign of preference in the smoothed
numerators is exactly the sign in the two training counts. -/
theorem add_one_preserves_preference (x y : Nat) :
    x+1 < y+1 ↔ x < y := by
  omega

/-- Two-coordinate one-hot loss with numerator p for the first destination and
d-p for the other. Multiplication by a realized count pools identical outcomes. -/
theorem binary_count_loss (a b p d : Int) :
    a*((p-d)*(p-d) + (d-p)*(d-p)) + b*(p*p + ((d-p)-d)*((d-p)-d)) =
      2*(a*((d-p)*(d-p)) + b*(p*p)) := by
  have h : (p-d)*(p-d) = (d-p)*(d-p) := by
    simp only [Int.mul_sub, Int.sub_mul, Int.mul_comm p d]
    omega
  have h' : (d-p)-d = -p := by omega
  rw [h, h', Int.neg_mul_neg]
  simp only [Int.mul_add]
  omega

end DestinationSmoothing
