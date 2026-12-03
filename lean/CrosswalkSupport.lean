import Std

/-! Arithmetic of published nominal map support, not a proof of file
extraction, geography resolution, or enrollment behavior. -/
namespace CrosswalkSupport

def totalPlans (onlyDifferent mixed neverDifferent : Nat) : Nat :=
  onlyDifferent + mixed + neverDifferent

/-- A one-record-per-plan count must include all the forced cases and
can add at most one per mixed case. -/
theorem equal_plan_envelope (forced mixed chosenMixed : Nat)
    (h : chosenMixed ≤ mixed) :
    forced ≤ forced + chosenMixed ∧ forced + chosenMixed ≤ forced + mixed := by
  omega

theorem envelope_width (forced mixed : Nat) :
    forced + mixed - forced = mixed := by omega

def strictMajority (changed unchanged : Nat) : Prop :=
  changed + unchanged < 2 * changed

theorem majority_iff (changed unchanged : Nat) :
    strictMajority changed unchanged ↔ unchanged < changed := by
  unfold strictMajority
  omega

/-- Duplicating only records belonging to a single certain-change plan
can reverse a strict majority without changing any plan's support.
This uses one change plan and two no-change plans. -/
theorem row_multiplicity_reverses_majority (changeRecords : Nat)
    (h : 2 < changeRecords) :
    ¬ strictMajority 1 2 ∧ strictMajority changeRecords 2 := by
  rw [majority_iff, majority_iff]
  exact ⟨by decide, h⟩

end CrosswalkSupport
