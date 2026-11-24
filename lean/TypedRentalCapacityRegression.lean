import TypedRentalCapacity
open TypedRentalCapacity

-- Equal unit totals, but six strictly constrained households lack a fitting unit.
example : min (4 + 8) (min (10 + 2) (4 + 2)) = (6 : Nat) := by decide
example : Feasible 4 8 10 2 4 0 2 := by simp [Feasible]
example : Feasible 4 8 4 8 4 0 8 := by simp [Feasible]
-- A small household can use an unused large unit, but not the reverse.
example : Feasible 2 0 0 2 0 2 0 ∧ ¬ Feasible 0 2 2 0 0 0 2 := by
  simp [Feasible]
