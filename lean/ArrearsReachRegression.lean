import ArrearsReach

open ArrearsReach

example : touched [0, 0, 0] = 0 ∧ unpaid 10 [0, 0, 0] = 30 := by decide
example : settled 10 [10, 0, 10] * 10 = dollars [10, 0, 10] := by decide
example : unpaid 10 [10, 1, 9] + dollars [10, 1, 9] = 30 := by decide
