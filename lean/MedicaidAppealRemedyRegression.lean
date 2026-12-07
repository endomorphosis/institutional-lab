import MedicaidAppealRemedy

open MedicaidAppealRemedy

example : feasible 9 5 6 2 ∧ feasible 9 5 6 5 := by
  unfold feasible
  decide

example : ¬ feasible 9 5 6 1 ∧ ¬ feasible 9 5 6 6 := by
  unfold feasible
  decide

example : lower 10 5 5 = 0 ∧ lower 5 5 5 + lower 5 0 0 = 5 := by
  unfold lower
  decide

example : upper 5 5 = 5 ∧ upper 5 0 + upper 0 5 = 0 := by
  unfold upper
  decide
