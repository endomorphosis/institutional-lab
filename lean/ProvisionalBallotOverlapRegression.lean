import ProvisionalBallotOverlap
open ProvisionalBallotOverlap

-- Different local mixes can make both pooled endpoints strictly too wide.
example : lower 10 5 5 < lower 5 4 4 + lower 5 1 1 := by decide
example : upper 4 1 + upper 1 4 < upper 5 5 := by decide

example : lower 5 4 4 = 3 ∧ upper 4 4 = 4 := by decide
