import ProcurementExit
open ProcurementExit

-- Doubled payoff units retain the gain 5/2. Finding numerator is 8 vs 1 out of 20.
example : payoff 20 5 8 8 4 2 - payoff 20 0 1 8 4 2 = -12 := by decide
example : payoff 20 5 8 8 4 1 - payoff 20 0 1 8 4 1 = 16 := by decide
example : payoff 20 5 8 8 4 0 - payoff 20 0 1 8 4 0 = 44 := by decide
example : payoff 20 5 8 0 4 2 - payoff 20 0 1 0 4 2 = 44 := by decide
example : payoff 20 5 1 8 4 2 - payoff 20 0 1 8 4 2 = 100 := by decide
