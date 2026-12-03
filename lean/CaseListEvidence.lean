import Std.Tactic

/-! Accounting for an observed closing list and unobserved service classes.
The counts represent cases in a fixed scope and time, not distinct persons. -/
namespace CaseListEvidence

/-- Within an absent row, cases with effective service, actual but not
established effective service, and no actual service sum to the row. -/
def completion (outside actual effective : Nat) : Prop :=
  ∃ effectiveCases otherActual noActual : Nat,
    effectiveCases = effective ∧
    effectiveCases + otherActual = actual ∧
    effectiveCases + otherActual + noActual = outside

/-- The observed row alone allows every nested actual/effective
completion. No claim is made about which completion occurred. -/
theorem completion_iff (outside actual effective : Nat) :
    completion outside actual effective ↔ effective ≤ actual ∧ actual ≤ outside := by
  constructor
  · rintro ⟨a, b, c, ha, hab, habc⟩
    omega
  · rintro ⟨hea, hao⟩
    exact ⟨effective, actual - effective, outside - actual, rfl, by omega, by omega⟩

theorem effective_range (outside effective : Nat) :
    (∃ actual, completion outside actual effective) ↔ effective ≤ outside := by
  constructor
  · rintro ⟨actual, h⟩
    obtain ⟨hea, hao⟩ := (completion_iff outside actual effective).1 h
    omega
  · intro he
    exact ⟨effective, (completion_iff outside effective effective).2 ⟨Nat.le_refl _, he⟩⟩

/-- A published cumulative change equals the latest bin plus the
revision of prior bins minus the change in the sum-minus-total residual. -/
theorem vintage_bridge (priorBins priorTotal newPriorBins latest newTotal : Int) :
    newTotal - priorTotal =
      latest + (newPriorBins - priorBins) -
        ((newPriorBins + latest - newTotal) - (priorBins - priorTotal)) := by
  omega

end CaseListEvidence
