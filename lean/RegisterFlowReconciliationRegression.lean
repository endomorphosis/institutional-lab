import RegisterFlowReconciliation

open RegisterFlowReconciliation

example : Compatible 9112 524 (-524) 9636 0 := by
  unfold Compatible
  decide

example : Compatible 9112 524 9112 0 9636 := by
  unfold Compatible
  decide

example : ¬ (∃ a b, Compatible 9112 524 9113 a b) := by
  rw [sharp_signed_range]
  decide
