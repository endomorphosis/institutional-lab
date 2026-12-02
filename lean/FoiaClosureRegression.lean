import FoiaClosure

open FoiaClosure

example : Feasible 147587 105413 70019 38691 := by unfold Feasible; decide

example : Feasible 147587 105413 70019 27845 ∧
    Feasible 147587 105413 70019 70019 := by
  exact endpoint_witnesses 147587 105413 70019 (by decide) (by decide)

example : ¬ Feasible 147587 105413 70019 27844 := by unfold Feasible; decide
