import AttendanceFundingExit
open AttendanceFundingExit

example : four 100 100 100 99 99 99 99 = [300,299,298,297] := by
  simpa using permanent_rolling 100 1 (by decide)

example : four 100 100 100 99 100 100 100 = [300,300,300,300] := by
  simpa using pulse_rolling 100 1 (by decide)

example : funded3 15 15 0 1 = 30 := by decide
example : funded3 1 4 10 11 = 33 := by decide
