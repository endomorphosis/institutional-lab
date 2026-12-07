import ExitPrioritySignal

open PrioritySignal

example : lowEdge 8 5 5 = 0 ∧ highEdge 8 5 5 = -16 := by decide
example : lowEdge 8 2 8 = 6 ∧ highEdge 8 2 8 = -22 := by decide
example : lowEdge 8 8 8 = 24 ∧ highEdge 8 8 8 = -40 := by decide
example : lowEdge 8 0 8 = 0 ∧ highEdge 8 0 8 = -16 := by decide
