import Std

namespace AuditCommonEffectProfile

/-- Completing the square with denominators cleared. The positive
    coefficient is used separately when comparing discrepancy levels. -/
theorem profile_identity (a b c x : Int) :
    a*(a*x*x - (b+b)*x + c) - (a*c - b*b) = (a*x-b)*(a*x-b) := by
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  rw [Int.mul_comm b (a*x)]
  have h₁ : a*(a*x*x) = a*x*(a*x) := by ac_rfl
  have h₂ : a*(b*x) = a*x*b := by ac_rfl
  rw [h₁, h₂]
  omega

/-- The cleared optimum is a lower bound without assuming it is reached
    by an integer effect coordinate. -/
theorem profile_lower_bound (a b c x : Int) :
    a*c - b*b ≤ a*(a*x*x - (b+b)*x + c) := by
  have h := profile_identity a b c x
  have hn : 0 ≤ (a*x-b)*(a*x-b) := by
    by_cases hsign : 0 ≤ a*x-b
    · exact Int.mul_nonneg hsign hsign
    · have hh : a*x-b ≤ 0 := by omega
      exact Int.mul_nonneg_of_nonpos_of_nonpos hh hh
  omega

end AuditCommonEffectProfile
