import Std.Tactic

namespace MobilityTransferFreeze

-- For category masses over a common denominator d and weight a/b,
-- the blended numerator is a*l + (b-a)*n over b*d.
theorem two_category_blend_preserves_mass
    (a b d l₁ l₂ n₁ n₂ : Int) (hl : l₁ + l₂ = d) (hn : n₁ + n₂ = d) :
    (a*l₁ + (b-a)*n₁) + (a*l₂ + (b-a)*n₂) = b*d := by
  calc
    _ = a*(l₁+l₂) + (b-a)*(n₁+n₂) := by simp only [Int.mul_add]; omega
    _ = b*d := by rw [hl, hn]; simp only [Int.sub_mul]; omega

theorem zero_support_cannot_appear_if_both_inputs_zero (a b : Int) :
    a*0 + (b-a)*0 = 0 := by simp

end MobilityTransferFreeze
