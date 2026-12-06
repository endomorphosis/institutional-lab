import CoalitionCommonSelector

open CoalitionCommonSelector

example : totals false true true = (2, 2) := by decide
example : totals true true true = (4, 2) := by decide
example : totals true false true = (3, 2) := by decide
example : totals false false false = (1, 1) := by decide
