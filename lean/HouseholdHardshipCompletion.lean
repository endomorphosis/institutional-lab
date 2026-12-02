import Std

namespace HouseholdHardshipCompletion

/-- For the 2 by 2 determinant, moving mass from a discordant to an
    adjacent concordant cell cannot reduce the gap at fixed total. -/
theorem move_to_neither (a b c d m : Int) (hc : 0 ≤ c) (hd : 0 ≤ d) (hm : 0 ≤ m) :
    a*d - b*c ≤ (a + m)*d - (b - m)*c := by
  simp only [Int.add_mul, Int.sub_mul]
  have h₁ := Int.mul_nonneg hm hd
  have h₂ := Int.mul_nonneg hm hc
  omega

/-- The move to both-positive uses the same sign with the other two
    fixed cells. Transposition gives the remaining adjacent moves. -/
theorem move_to_both (a b c d m : Int) (ha : 0 ≤ a) (hb : 0 ≤ b) (hm : 0 ≤ m) :
    a*d - b*c ≤ a*(d + m) - b*(c - m) := by
  simp only [Int.mul_add, Int.mul_sub]
  have h₁ := Int.mul_nonneg ha hm
  have h₂ := Int.mul_nonneg hb hm
  omega

/-- Among cells with the same sum, maximizing the product minimizes
    the squared difference between the two masses. -/
theorem balanced_product (x y : Int) :
    4*(x*y) + (x-y)*(x-y) = (x+y)*(x+y) := by
  simp only [Int.sub_mul, Int.mul_sub, Int.add_mul, Int.mul_add]
  rw [Int.mul_comm y x]
  omega

end HouseholdHardshipCompletion
