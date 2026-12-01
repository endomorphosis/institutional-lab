import Std

namespace HouseholdHardshipRegions

/-- With a common denominator, inserting the region-standardized product
    splits the pooled gap into the within-region and between-region terms. -/
theorem split_gap (joint standardized pooled : Int) :
    (joint - standardized) + (standardized - pooled) = joint - pooled := by
  omega

/-- In a two-stratum special case with integer-scaled rates, the numerator
    of the between-stratum component has the sign of the product of the
    two rate differences when both weights are positive. -/
theorem two_stratum_between (w v f g t u : Int) :
    (w + v) * (w * f * t + v * g * u) -
      (w * f + v * g) * (w * t + v * u) =
    w * v * (f - g) * (t - u) := by
  simp only [Int.mul_add, Int.add_mul, Int.sub_mul, Int.mul_sub,
    Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

end HouseholdHardshipRegions
