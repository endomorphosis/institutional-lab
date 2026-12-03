import ProtectedBalance

open ProtectedBalance

example : protectedAmount 1000 2500 = 1000 ∧ excess 1000 2500 = 0 := by decide
example : protectedAmount 5000 3000 = 3000 ∧ excess 5000 3000 = 2000 := by decide
example : protectedAmount 3000 2000 = 2000 ∧ excess 3000 2000 = 1000 := by decide
example : ¬ accountNotice 0 5000 ∧ ¬ accountNotice 5000 0 := by
  unfold accountNotice
  decide
