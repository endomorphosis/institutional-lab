import SuccessionRetention

open SuccessionRetention

example : stay 4 1 2 3 6 false = false := by decide
example : stay 4 1 2 3 6 true = true := by decide
example : stay 4 1 2 4 6 true = false := by decide
example : stay 4 1 2 3 4 true = true := by decide
