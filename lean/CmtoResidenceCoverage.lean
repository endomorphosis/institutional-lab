import Lean

namespace CmtoResidenceCoverage

/-- Observed signed mass is already standardized on the target scale. -/
def difference (observed completedT completedC : Int) : Int :=
  observed + completedT - completedC

/-- Exact set of scaled integer differences with missing binary masses. -/
theorem attainable_iff (observed missingT missingC value : Int)
    (hT : 0 ≤ missingT) (hC : 0 ≤ missingC) :
    (∃ t c, 0 ≤ t ∧ t ≤ missingT ∧ 0 ≤ c ∧ c ≤ missingC ∧
      difference observed t c = value) ↔
      observed - missingC ≤ value ∧ value ≤ observed + missingT := by
  unfold difference
  constructor
  · rintro ⟨t, c, ht0, ht1, hc0, hc1, heq⟩
    omega
  · rintro ⟨hl, hu⟩
    by_cases h : value ≤ observed
    · exact ⟨0, observed - value, by omega, by omega, by omega, by omega, by omega⟩
    · exact ⟨value - observed, 0, by omega, by omega, by omega, by omega, by omega⟩

/-- The separation of date intervals bounds the change; no stochastic premise. -/
theorem change_bound (early late missingEarlyT missingEarlyC missingLateT missingLateC
    earlyValue lateValue : Int)
    (eL : early - missingEarlyC ≤ earlyValue) (eU : earlyValue ≤ early + missingEarlyT)
    (lL : late - missingLateC ≤ lateValue) (lU : lateValue ≤ late + missingLateT) :
    late - missingLateC - (early + missingEarlyT) ≤ lateValue - earlyValue ∧
      lateValue - earlyValue ≤ late + missingLateT - (early - missingEarlyC) := by
  omega

/-- Opposing date corners produce both bounds when completions may vary freely. -/
theorem change_corners (early late missingEarlyT missingEarlyC missingLateT missingLateC : Int) :
    difference late 0 missingLateC - difference early missingEarlyT 0 =
      late - missingLateC - (early + missingEarlyT) ∧
    difference late missingLateT 0 - difference early 0 missingEarlyC =
      late + missingLateT - (early - missingEarlyC) := by
  unfold difference
  omega

end CmtoResidenceCoverage
