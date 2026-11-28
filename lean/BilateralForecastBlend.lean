import Std

namespace BilateralForecastBlend

/-- Denominator-cleared identity for the squared error in one coordinate.
The two inputs use the same scale; the blend uses fifteen times that scale.
Summing and averaging preserves the identity, not an empirical ranking. -/
theorem squared_error_mix (x y : Int) :
    (14*x + y)*(14*x + y) + 14*(x-y)*(x-y) =
      15*(14*(x*x) + y*y) := by
  simp only [Int.add_mul, Int.mul_add, Int.sub_mul, Int.mul_sub]
  have h1 : (14*x)*(14*x) = 196*(x*x) := by
    calc
      (14*x)*(14*x) = 14*(x*(14*x)) := by rw [Int.mul_assoc]
      _ = 14*(14*(x*x)) := by rw [Int.mul_left_comm x 14 x]
      _ = 196*(x*x) := by rw [← Int.mul_assoc]; rfl
  have h2 : 15*(14*(x*x)) = 210*(x*x) := by rw [← Int.mul_assoc]; rfl
  rw [h1, h2, Int.mul_assoc 14 x y, Int.mul_comm y (14*x),
    Int.mul_assoc 14 x y, Int.mul_assoc 14 x x, Int.mul_assoc 14 y x,
    Int.mul_assoc 14 y y, Int.mul_comm y x]
  omega

end BilateralForecastBlend
