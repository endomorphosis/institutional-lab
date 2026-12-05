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

-- Same reported means; uniformly rising, mixed, and uniformly declining links.
example : PaymentPanel 0 15 90000 89000 89881 95880 := by unfold PaymentPanel; decide
example : PaymentPanel 7 8 90000 89000 89881 94480 := by unfold PaymentPanel; decide
example : PaymentPanel 15 0 90000 89000 89881 92880 := by unfold PaymentPanel; decide
example : ¬ (∃ r bf br a eo, PaymentPanel 16 r bf br a eo) := by
  rw [payment_decline_count_sharp]
  decide
