import Std

namespace LibraryLoanMarginal

def positive (n : Int) : Int := max 0 n

/-- An extra loan counts toward the lender's net weight even at the zero boundary. -/
theorem lender_step (n : Int) :
    positive (n+1) - positive n = if 0 ≤ n then 1 else 0 := by
  simp only [positive]
  split <;> omega

/-- Home borrowing removes a bonus unit only if previously positive. -/
theorem home_step (n : Int) :
    positive (n-1) - positive n = if 0 < n then -1 else 0 := by
  simp only [positive]
  split <;> omega

theorem both_weights_change_pool_fixed (l h : Int) (hl : 0 ≤ l) (hh : 0 < h) :
    positive (l+1) + positive (h-1) = positive l + positive h := by
  have a := lender_step l
  have b := home_step h
  simp only [if_pos hl] at a
  simp only [if_pos hh] at b
  omega

/-- Cross-multiplied numerator for one more gross loan for this provider. -/
theorem lender_base_delta_numerator (gross own : Int) :
    (own+1)*gross - own*(gross+1) = gross-own := by
  simp only [Int.add_mul, Int.mul_add, Int.mul_comm]
  omega

/-- Cross-multiplied numerator for a row with unchanged gross weight. -/
theorem other_base_delta_numerator (gross own : Int) :
    own*gross - own*(gross+1) = -own := by
  simp only [Int.mul_add]
  omega

/-- A pool with positive totals is conserved after reallocation (cleared fractions). -/
theorem reallocation_cancels (pool before after : Int) :
    (pool*after)*before - (pool*before)*after = 0 := by
  have h : (pool*after)*before = (pool*before)*after := by ac_rfl
  omega

end LibraryLoanMarginal
