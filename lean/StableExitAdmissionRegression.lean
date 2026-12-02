import StableExitAdmission
open StableExitAdmission Slot
example : feasible b a = true := by decide
example : stable true b a = false := by decide
example : stable false a origin = false := by decide
example : stable true a origin = true ∧ payoffGap 10 4 7 a origin = 6 := by decide
example : stable false b a = true ∧ payoffGap 10 4 7 b a = -1 := by decide
example : payoffGap 4 4 7 a origin = 0 := by decide
