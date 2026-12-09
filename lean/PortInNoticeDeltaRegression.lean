import PortInNoticeDelta
open PortInNoticeDelta

example : authority 3 100 130 10 2 = 390 := by decide
example : authority 3 100 130 11 2 = 330 := by decide
example : nonreimbursable (ownerCost 3 130) (authority 3 100 130 11 2) = 60 := by decide
example : authority 3 130 100 11 2 = 300 := by decide
example : authority 3 130 130 11 2 = 390 := by decide
example : authority 3 100 130 400 0 = 390 := by decide
example : authority 3 100 130 11 3 = 300 := by decide
example : openBalance 330 310 = 20 ∧ credit 330 310 = 0 := by decide
example : openBalance 330 370 = 0 ∧ credit 330 370 = 40 := by decide
