import Std

namespace CountyVolumeBridge

/-- At fixed within-direction training shares, common scaling of the
    three volumes leaves the precise and the training pooled rates
    equivalent for the directional aggregate. -/
theorem proportional_counts_cancel (a b c ra rb rc pooled factor : Int)
    (h : a*ra + b*rb + c*rc = (a+b+c)*pooled) :
    factor*a*ra + factor*b*rb + factor*c*rc = (factor*(a+b+c))*pooled := by
  simp only [Int.mul_assoc, ← Int.mul_add]
  rw [h]

/-- The total forecast gap after a share change is exactly the gap
    attributable to deviations from a scaled training count vector. -/
theorem deviations_explain_gap
    (a b c ra rb rc pooled factor x y z : Int)
    (h : a*ra + b*rb + c*rc = (a+b+c)*pooled) :
    x*(ra-pooled) + y*(rb-pooled) + z*(rc-pooled) =
      (x-factor*a)*(ra-pooled) + (y-factor*b)*(rb-pooled) + (z-factor*c)*(rc-pooled) := by
  have h' := proportional_counts_cancel a b c ra rb rc pooled factor h
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_assoc,
    Int.mul_add, Int.add_mul] at h' ⊢
  omega

end CountyVolumeBridge
