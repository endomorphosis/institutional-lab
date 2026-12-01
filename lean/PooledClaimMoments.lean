import Std

namespace PooledClaimMoments

/-- Two local one-unit caps cannot beat a pooled two-unit cap on total unpaid. -/
theorem pooling_not_worse (a b : Int) :
    max 0 (a+b-2) ≤ max 0 (a-1) + max 0 (b-1) := by
  simp only [Int.max_def]
  split <;> split <;> split <;> omega

/-- Sharp scaled shortage bounds from centered mean and variance on 0,...,4.
    The q values are integer weights and mass is the total weight. -/
theorem pooled_shortfall_bounds (q0 q1 q3 q4 mass : Int)
    (h0 : 0 ≤ q0) (h1 : 0 ≤ q1) (h3 : 0 ≤ q3) (h4 : 0 ≤ q4)
    (hmean : 2*q0 + q1 = q3 + 2*q4)
    (hsecond : 4*q0 + q1 + q3 + 4*q4 = mass) :
    mass ≤ 4*(q3+2*q4) ∧ 2*(q3+2*q4) ≤ mass := by
  omega

end PooledClaimMoments
