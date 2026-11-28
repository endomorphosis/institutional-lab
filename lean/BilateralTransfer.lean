import BilateralBrierBounds

namespace BilateralTransfer

/-- With n other categories and integer uniform weight u, the
denominator-cleared Brier loss is independent of the realized category. -/
theorem uniform_anchor (n u : Int) :
    BilateralBrierBounds.scaledOneHot u (n*(u*u)) ((n+1)*u) =
      n*(n+1)*(u*u) := by
  have shift : u-(n+1)*u = -(n*u) := by
    rw [Int.add_mul, Int.one_mul]
    omega
  unfold BilateralBrierBounds.scaledOneHot
  rw [shift, Int.neg_mul_neg, Int.mul_add, Int.mul_one, Int.add_mul]
  congr 1
  ac_rfl

/-- A strictly negative certified upper bound decides the paired comparison. -/
theorem beats_when_upper_negative (a b hi : Int) (h : a-b ≤ hi) (hn : hi < 0) : a < b := by
  omega

end BilateralTransfer
