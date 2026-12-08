import Std.Tactic

namespace PlebisciteCovariance

/-- Two marginal errors bound the pair covariance by ± their product.
    The input is only a bound, not an independence assumption. -/
theorem variance_endpoints (s t covar : Int)
    (lo : -(s*t) ≤ covar) (hi : covar ≤ s*t) :
    (s-t)*(s-t) ≤ s*s+t*t-2*covar ∧
    s*s+t*t-2*covar ≤ (s+t)*(s+t) := by
  simp only [Int.sub_mul, Int.mul_sub, Int.add_mul, Int.mul_add]
  rw [Int.mul_comm t s]
  omega

/-- Algebra on already-scaled integer terms: the cross term must
    exceed the base variance term minus squared coefficient change. -/
theorem strict_crossing_rearrangement (deltaSq base cross : Int) :
    (base-cross < deltaSq ↔ base-deltaSq < cross) := by omega

theorem crossing_for_every_variance (variance upper cutoff : Int)
    (inside : variance ≤ upper) (strict : upper < cutoff) : variance < cutoff := by omega

theorem no_crossing_at_or_below_lower (variance lower cutoff : Int)
    (inside : lower ≤ variance) (below : cutoff ≤ lower) : ¬ variance < cutoff := by omega

theorem boundary_can_tie (lower upper cutoff : Int)
    (lo : lower < cutoff) (hi : cutoff ≤ upper) :
    ∃ v, lower ≤ v ∧ v ≤ upper ∧ ¬ v < cutoff := by
  exact ⟨upper, by omega, by omega, by omega⟩

end PlebisciteCovariance
