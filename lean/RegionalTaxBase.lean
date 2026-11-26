import Lean

namespace RegionalTaxBase

-- Quantities share one exact capacity unit. The assigned pool shares
-- sum to the pooled amount; the residual remains local.
theorem internal_conserves (localPart : Int) :
    -localPart + localPart + 0 = 0 := by omega

theorem external_leakage (localPart shareA shareB shareC moved : Int)
    (h : localPart + shareA + shareB + shareC = moved) :
    (-(localPart + shareA)) + (-shareB) + (-shareC) = -moved ∧
    (-(localPart + shareA)) + (-shareB) + (-shareC) + moved = 0 := by omega

theorem boundary_cost_gap (localPart shareA : Int) (h : 0 ≤ shareA) :
    localPart ≤ localPart + shareA := by omega

theorem boundary_changes_threshold (localPart shareA threshold : Int)
    (h1 : localPart < threshold) (h2 : threshold ≤ localPart + shareA) :
    ¬ threshold ≤ localPart ∧ threshold ≤ localPart + shareA := by omega

def scaledCapacity (denom retained weight rate total own : Int) : Int :=
  (denom * retained) * own + weight * (rate * total)

theorem local_loss_internal (denom retained weight rate total own moved : Int) :
    scaledCapacity denom retained weight rate total own -
    scaledCapacity denom retained weight rate total (own - moved) =
    (denom * retained) * moved := by
  simp only [scaledCapacity, Int.mul_sub]
  omega

theorem local_loss_external (denom retained weight rate total own moved : Int) :
    scaledCapacity denom retained weight rate total own -
    scaledCapacity denom retained weight rate (total - moved) (own - moved) =
    (denom * retained) * moved + weight * (rate * moved) := by
  simp only [scaledCapacity, Int.mul_sub]
  omega

end RegionalTaxBase
