import WorkplaceReceiptOverlap

open WorkplaceReceiptOverlap

example : loss 1 1 0 4 4 0 = loss 1 1 1 4 4 0 := by
  exact no_credit_invariance 1 1 0 1 4 4

example : ¬ feasible 5 4 4 2 ∧ feasible 5 4 4 3 := by
  unfold feasible
  decide

example : opening 2 4 4 4 = 8 ∧ closing 2 1 1 0 4 4 4 = 8 ∧
    closing 2 1 1 1 4 4 4 = 4 := by
  unfold opening closing
  decide
