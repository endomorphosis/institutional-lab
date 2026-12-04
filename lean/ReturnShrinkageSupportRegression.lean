import ReturnShrinkageSupport

open ReturnShrinkageSupport

example : gain 1 2 1 2 = 0 := by decide
example : gain 1 2 2 3 > 0 ∧ gain 2 2 2 3 < 0 := by decide
example : gain 1 2 (-1) 1 < 0 ∧ gain 1 2 1 1 > 0 := by decide
