import ParcoursupCohortBridge

open ParcoursupCohortBridge

example : gap 0 2 = 2 := by decide
example : gap 3 2 = 0 := by decide
example : gap (0+4) (2+1) = 0 ∧ gap 0 2 + gap 4 1 = 2 := by decide
example : gap 1 4 = 3 ∧ min (1 : Int) 4 + gap 1 4 = 4 := by decide
