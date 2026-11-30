import DepositRolloverExit
open DepositRolloverExit

example : need 700 50 0 > 250 ∧ need 700 50 600 ≤ 250 := by decide
example : 250 - need 700 50 600 - 110 = -10 := by decide
