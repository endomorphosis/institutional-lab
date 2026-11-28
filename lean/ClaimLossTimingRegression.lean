import ClaimLossTiming

open ClaimLossTiming

example : Feasible 4 1 1 0 := ⟨1, 1, 2, by decide, by decide, by decide⟩
example : Feasible 4 1 1 1 := ⟨0, 0, 3, by decide, by decide, by decide⟩

example : weightedLoss 1 0 6561 0 = weightedLoss 1 1 6561 0 := by
  decide
