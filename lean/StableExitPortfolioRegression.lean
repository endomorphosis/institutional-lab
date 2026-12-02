import StableExitPortfolio
open StableExitPortfolio Slot

example : gap 10 11 0 0 a b = -1 ∧ gap 10 11 0 0 b a = -1 := by decide
example : gap 10 11 0 1 b a = 0 := by decide
example : gap 10 11 0 2 a b = -1 ∧ gap 10 11 0 2 b a = 1 := by decide
example : gap 10 11 0 (-2) b a = -3 := by decide
