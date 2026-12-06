import ArchigosTenureExposure

open ArchigosTenureExposure

example : value 1 1 1 1 1 6 3 3 3 3 = 18 ∧ value 1 1 1 1 1 6 6 6 6 3 = 27 := by decide
example : feasible 6 5 5 3 3 := by
  unfold feasible
  decide
