import ProtectedBalance

/-! Amount arithmetic after source-specific deposit selection on a single
account. Dates, applicability, and the interpretation of source text are
inputs, not conclusions of this module. -/
namespace LookbackDisagreement

def stateFloor (balance base eligibleTotal : Nat) : Nat :=
  min balance (max base eligibleTotal)

/-- Additional eligible deposits can increase, but never lower, the
balance-capped floor when all other inputs are held fixed. -/
theorem state_floor_monotone (b s short long : Nat) (h : short ≤ long) :
    stateFloor b s short ≤ stateFloor b s long := by
  unfold stateFloor
  simp only [Nat.min_def, Nat.max_def]
  repeat' first | omega | split

/-- A positive modeled gap occurs only if the longer-window total exceeds
both the base and the shorter total, and the balance leaves room for it. -/
theorem state_floor_strict_iff (b s short long : Nat) :
    stateFloor b s short < stateFloor b s long ↔
      max s short < long ∧ max s short < b := by
  unfold stateFloor
  simp only [Nat.min_def, Nat.max_def]
  repeat' first | omega | split

/-- For nested protections over the same dollars, the max of the two
balance-capped lower bounds equals capping their max. No additivity or
priority rule for distinct accounts or different balance clocks is assumed. -/
theorem nested_floor_identity (b a c : Nat) :
    max (min b a) (min b c) = min b (max a c) := by
  simp only [Nat.min_def, Nat.max_def]
  repeat' first | omega | split

end LookbackDisagreement
