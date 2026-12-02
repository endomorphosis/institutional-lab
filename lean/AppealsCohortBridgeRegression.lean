import AppealsCohortBridge
open AppealsCohortBridge
example : (5212 - 1183 : Nat) + (3779 - (3680 - 1183)) = 5311 := by decide
example : ∃ p n : Nat, p ≤ 5212 ∧ n ≤ 3779 ∧ p + n = 3680 ∧ 99 + n = 3779 :=
  (absent_iff 5212 3779 3680 99).2 (by decide)
example : ∃ p n : Nat, p ≤ 5212 ∧ n ≤ 3779 ∧ p + n = 3680 ∧ 3779 + n = 3779 :=
  (absent_iff 5212 3779 3680 3779).2 (by decide)
example : (5212 + 3779 - 3680 : Int) - 5292 = 26 - 7 := by decide
