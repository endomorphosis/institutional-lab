import CommonsDivisionEnvelope
open CommonsDivisionEnvelope

example : delete 82 3 = 79 := by decide
example : replace 82 3 (-3) = 76 := by decide
example : delete (-4) (-3) = -1 := by decide
example : replace (-7) (-3) 3 = -1 := by decide
example : replace 6 3 (-3) = 0 := by decide
example : replace 5 3 (-3) = -1 := by decide
example : replace 5 0 0 = 5 := by decide
example : 0 < replace 88 3 (-3) :=
  (recorded_case_sign 88 3 (-3) (by simp [recordedMargins]) (by decide) (by decide)).2
