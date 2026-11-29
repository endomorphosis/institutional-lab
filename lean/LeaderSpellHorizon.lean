import Lean

/-! Inclusive horizon arithmetic. An incumbent is observed in office through
day `cutoff`, so a later exit must be strictly after it. -/
namespace LeaderSpellHorizon

/-- An exit by the horizon is possible after right censoring exactly when
the observation ends strictly before the horizon. -/
theorem event_completion_iff (cutoff horizon : Nat) :
    (∃ exitDay, cutoff < exitDay ∧ exitDay ≤ horizon) ↔ cutoff < horizon := by
  constructor
  · rintro ⟨d, a, b⟩
    exact Nat.lt_of_lt_of_le a b
  · intro h
    exact ⟨cutoff + 1, by omega, by omega⟩

/-- Remaining in office past the horizon is always consistent with a censored spell. -/
theorem no_event_completion (cutoff horizon : Nat) :
    ∃ exitDay, cutoff < exitDay ∧ horizon < exitDay := by
  exact ⟨cutoff + horizon + 1, by omega, by omega⟩

/-- The total cohort denominator includes unresolved spells; the numerator
can be anywhere between known events and known events plus unknowns. -/
theorem completed_count_bounds (known unknown filled : Nat) (h : filled ≤ unknown) :
    known ≤ known + filled ∧ known + filled ≤ known + unknown := by
  omega
end LeaderSpellHorizon
