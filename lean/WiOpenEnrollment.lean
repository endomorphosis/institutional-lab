import Std

/-! Conditional accounting, not an inference about agency data or cash. -/
namespace WiOpenEnrollment

def net (rev10 exp10 rev27 exp27 : Int) : Int :=
  (rev10 - exp10) + (rev27 - exp27)

theorem signed_adjustment_once (r e s f a adjusted : Int)
    (h : adjusted = e - a) : net r adjusted s f = net r e s f + a := by
  unfold net
  omega

theorem balanced_funds_zero_net (r e s f : Int) (h₁ : r = e) (h₂ : s = f) :
    net r e s f = 0 := by
  unfold net
  omega

theorem positive_rate_preserves_positive_count (i o rate : Int)
    (h₁ : o < i) (h₂ : 0 < rate) : 0 < (i - o) * rate := by
  exact Int.mul_pos (by omega) h₂

theorem negative_count_behind_suppression (i o : Int)
    (hi : 0 ≤ i ∧ i < 20) (ho : 20 ≤ o) : i - o < 0 := by omega

theorem positive_count_behind_suppression (i o : Int)
    (hi : 20 ≤ i) (ho : 0 ≤ o ∧ o < 20) : 0 < i - o := by omega

/-- Same toy headcount, different funding status on just one outgoing student. -/
theorem equal_toy_count_does_not_imply_equal_aid (base higher : Int)
    (h : base < higher) :
    (1 : Int) - 1 = 0 ∧ net base base 0 0 = 0 ∧ net base higher 0 0 < 0 := by
  refine ⟨by decide, ?_, ?_⟩
  · simp [net]
  · unfold net
    omega

theorem published_gross_arithmetic :
    (584666815 : Int) + 1444697 = 586111512 ∧
    73280 * 8224 - 586111512 = 16543208 := by decide

theorem mosinee_book_arithmetic :
    net 162554600 163110100 1374400 0 = 818900 ∧
    ((199 : Int) - 207) * 822400 = -6579200 := by decide

end WiOpenEnrollment
