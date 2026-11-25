import Std.Tactic

namespace WaitDeadlineBounds

/-- Upper bound on the quadratic excess, yielding a lower bound on the late tail.
    Equally scaled rational times satisfy the same integer inequality. -/
theorem upper_excess_certificate (x d u : Int)
    (hx : 0 ≤ x) (hxu : x ≤ u) :
    x * (x-d) ≤ (if x ≤ d then 0 else u*(u-d)) := by
  by_cases h : x ≤ d
  · rw [if_pos h]
    exact Int.mul_nonpos_of_nonneg_of_nonpos hx (by omega)
  · rw [if_neg h]
    have h1 : x*(x-d) ≤ u*(x-d) :=
      Int.mul_le_mul_of_nonneg_right hxu (by omega)
    have h2 : u*(x-d) ≤ u*(u-d) :=
      Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    exact Int.le_trans h1 h2

/-- Upper bound on a late indicator, after integrating the quadratic. -/
theorem upper_tail_certificate (x d u : Int)
    (hx : 0 ≤ x) (hxu : x ≤ u) (hd : 0 ≤ d) :
    x*x + (if x ≤ d then 0 else u*d) ≤ (u+d)*x := by
  by_cases h : x ≤ d
  · rw [if_pos h, Int.add_zero]
    exact Int.mul_le_mul_of_nonneg_right (by omega) hx
  · rw [if_neg h, Int.add_mul]
    have h1 : x*(x-d) ≤ u*(x-d) :=
      Int.mul_le_mul_of_nonneg_right hxu (by omega)
    rw [Int.mul_sub, Int.mul_sub, Int.mul_comm x d] at h1
    omega

/-- Upper endpoint on {0,3,5}; milliyears and mass over 10,000. -/
theorem five_year_maximum_witness :
    (2502 : Int) + 6795 + 703 = 10000 ∧
    (6795 : Int)*3000 + 703*5000 = 10000*2390 ∧
    (6795 : Int)*3000^2 + 703*5000^2 = 10000*7873000 ∧
    (2502 : Int) + 6795 = 9297 := by
  decide

theorem ceiling_can_change_possibility :
    (3297 : Int)*35 < 4000*31 ∧ 10000*31 < 9297*35 := by
  decide

end WaitDeadlineBounds
