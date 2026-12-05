import LAVoucherIncumbency

open LAVoucherIncumbency

example : Feasible 7 13 8 44 := by
  unfold Feasible
  decide
example : ¬ (∃ a b c, Feasible 16 a b c) := by
  rw [overlap_sharp]
  decide
example : ¬ Feasible 15 5 0 37 := by
  unfold Feasible
  decide
