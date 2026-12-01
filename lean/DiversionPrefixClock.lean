import Std

namespace DiversionPrefixClock

/-- For a common positive scale, the three-tick score is strictly decreasing. -/
theorem third_prefix_decreasing (a b d : Int)
    (ha : 0 ≤ a) (hab : a < b) (hd : 0 < d) :
    d*d - b*(d+b) < d*d - a*(d+a) := by
  have hp : 0 < b - a := by omega
  have hq : 0 < d + b + a := by omega
  have step := Int.mul_pos hp hq
  rw [Int.sub_mul, Int.mul_add, Int.mul_add, Int.mul_add, Int.mul_add,
    Int.mul_comm a b] at step
  rw [Int.mul_add, Int.mul_add]
  omega

/-- The fourth observed prefix is a strictly positive factored polynomial. -/
theorem fourth_prefix_positive (n d : Int) (hn : 0 ≤ n) (hnd : n < d) :
    0 < d*d*d - n*d*d - n*n*d + n*n*n := by
  have h : 0 < d-n := by omega
  have eqn : d*d*d - n*d*d - n*n*d + n*n*n = (d-n)*(d-n)*(d+n) := by
    simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
    simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm] <;> omega
  rw [eqn]
  exact Int.mul_pos (Int.mul_pos h h) (by omega)

/-- Adding a nonnegative payment to an already positive prefix retains its sign. -/
theorem add_payment_positive (prior payment : Int) (hp : 0 < prior)
    (hn : 0 ≤ payment) : 0 < prior + payment := by omega

/-- The sixth observed prefix is strictly positive; the seventh adds zero. -/
theorem final_prefix_positive (n d : Int) (hn : 0 ≤ n) (hnd : n < d) :
    0 < d*d*d*d*d - n*d*d*d*d - n*n*d*d*d + n*n*n*d*d + n*n*n*n*d - n*n*n*n*n := by
  have hd : 0 < d := by omega
  have h : 0 < d-n := by omega
  have sq : d*d-n*n = (d-n)*(d+n) := by
    simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
    rw [Int.mul_comm d n]
    omega
  have hp : 0 < d*d-n*n := by
    rw [sq]
    exact Int.mul_pos h (by omega)
  have h4 : 0 ≤ n*n*n*n := Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg hn hn) hn) hn
  have eqn : d*d*d*d*d - n*d*d*d*d - n*n*d*d*d + n*n*n*d*d + n*n*n*n*d - n*n*n*n*n =
      (d-n)*((d*d-n*n)*(d*d) + n*n*n*n) := by
    simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
    simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm] <;> omega
  rw [eqn]
  have main := Int.mul_pos hp (Int.mul_pos hd hd)
  exact Int.mul_pos h (by omega)

end DiversionPrefixClock
