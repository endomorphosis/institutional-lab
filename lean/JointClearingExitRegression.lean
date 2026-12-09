import JointClearingExit

open JointClearingExit

example : Coupling 4 2 2 0 := by exact ⟨0, 2, 2, by decide, by decide, by decide⟩
example : Coupling 4 2 2 2 := by exact ⟨2, 0, 0, by decide, by decide, by decide⟩
example : ¬ Coupling 4 3 3 1 := by
  rw [sharp_overlap 4 3 3 1]
  decide
example : loss 2 2 0 2 0 false = loss 2 2 2 2 0 false := by decide
