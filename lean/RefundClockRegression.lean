import RefundClock

open RefundClock

example : available 100 40 true = 100 ∧ available 100 40 false = 60 := by decide
example : 80 ≤ available 100 40 true ∧ ¬ 80 ≤ available 100 40 false := by decide
example : margin 3 5 0 1 = -2 ∧ margin 3 5 0 0 = 3 := by decide
example : margin 3 5 1 1 = 3 ∧ margin 3 3 0 1 = 0 := by decide
