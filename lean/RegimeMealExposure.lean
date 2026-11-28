import Std.Tactic

namespace RegimeMealExposure

theorem nested_count_partition (possible opening reached : Int) :
    (possible - opening) + (opening - reached) + reached = possible := by
  omega

-- Algebra underlying a symmetric two-factor comparison. The statement is
-- generic in exposure and rate numerators after using a common denominator.
theorem twice_change_is_sum_of_symmetric_terms (n0 n1 r0 r1 : Int) :
    (n1 - n0) * (r1 + r0) + (n1 + n0) * (r1 - r0) =
      2 * (n1 * r1 - n0 * r0) := by
  simp only [Int.sub_mul, Int.mul_sub, Int.add_mul, Int.mul_add]
  omega

end RegimeMealExposure
