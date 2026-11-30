import BallotVoiceDiscipline
open BallotVoiceDiscipline

example : margin 8 5 26 = 0 ∧ margin 8 6 26 = 2 := by decide
example : advantage 1 3 0 1 = -2 ∧ advantage 1 3 1 1 = 1 := by decide
example : advantage 1 3 1 0 = 4 := by decide
