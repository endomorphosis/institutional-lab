import Std

namespace PairedMobilityScore

/-- One coordinate of excess Brier, cleared by the squared denominator. -/
def excess (p observed : Int) : Int := (p-observed)*(p-observed)

/-- At a common scale, an outcome-only quadratic cancels in a paired comparison.
This is algebra over integers, not a theorem about survey accuracy. -/
theorem contrast_affine (p q r : Int) :
    excess p r - excess q r = (p*p-q*q) - 2*(p-q)*r := by
  unfold excess
  simp only [Int.sub_mul, Int.mul_sub, Int.mul_assoc, Int.mul_comm r p, Int.mul_comm r q]
  omega

/-- Combining disjoint people's signed replicate weights gives the same
unnormalized paired contribution as summing their individual contributions. -/
theorem aggregate_signed_weights (x y loss : Int) :
    (x+y)*loss = x*loss+y*loss := Int.add_mul x y loss

/-- Merging the two within-state categories preserves total probability mass. -/
theorem merge_preserves_total (same within otherCounty interstate abroad : Int) :
    same + (within+otherCounty) + interstate + abroad =
      same + within + otherCounty + interstate + abroad := by omega

end PairedMobilityScore
