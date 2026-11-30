import FundedCashBridge

open FundedCashBridge

example : closeCash 27378500 22886507 50591455 326448 = 0 := by decide
example : closeDebt 326448 3907223 = 4233671 := by decide
example : endpointGap 49772229 66156939 120162839 = 4233671 := by decide
example : closeCash 100 80 40 (-25) = 115 ∧ closeDebt 40 (-25) = 15 := by decide
