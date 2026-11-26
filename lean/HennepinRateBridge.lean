import Std

namespace HennepinRateBridge

/-- One named monetary factor per term, in consistently scaled units. -/
theorem distribution_change_with_interaction (d0 d1 q0 q1 : Int) :
    d1*q1 - d0*q0 = q0*(d1-d0) + d0*(q1-q0) + (d1-d0)*(q1-q0) := by
  simp only [Int.mul_sub, Int.sub_mul]
  rw [Int.mul_comm q0 d1, Int.mul_comm q0 d0]
  omega

theorem anchored_rate_change
    (b0 b1 d0 d1 t0 t1 q0 q1 r0 r1 : Int)
    (old : b0*r0 = t0-d0*q0) (new : b1*r1 = t1-d1*q1) :
    b1*(r1-r0) = (t1-t0) - q0*(d1-d0) - d0*(q1-q0) -
      (d1-d0)*(q1-q0) - r0*(b1-b0) := by
  have dist := distribution_change_with_interaction d0 d1 q0 q1
  simp only [Int.mul_sub] at *
  rw [Int.mul_comm r0 b1, Int.mul_comm r0 b0]
  omega

/-- Applicable to any permutation of the four coordinate updates. -/
theorem telescoping_four (r0 r1 r2 r3 r4 : Int) :
    (r1-r0)+(r2-r1)+(r3-r2)+(r4-r3) = r4-r0 := by
  omega

theorem target_freeze_residual (base r0 frozen actual t0 t1 shared : Int)
    (hf : base*frozen = t0-shared) (ha : base*actual = t1-shared) :
    base*(actual-r0) = (t1-t0) + base*(frozen-r0) := by
  simp only [Int.mul_sub]
  omega

end HennepinRateBridge
