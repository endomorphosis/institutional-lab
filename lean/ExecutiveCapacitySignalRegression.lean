import ExecutiveCapacitySignal
open ExecutiveCapacitySignal

example : signalCost 7 12 200 800 = 450 * 12 := by decide
example : signalCost 7 12 800 200 = 550 * 12 := by decide
example : signalCost 3 5 200 800 < 450 * 5 ∧ 550 * 5 < signalCost 3 5 800 200 := by decide
example : signalCost 3 5 380 320 - signalCost 3 5 320 380 = 60 := by decide
