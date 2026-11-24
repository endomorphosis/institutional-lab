import ScoreExitCapacity

open ScoreExitCapacity

example : additional 2 4 2 = 0 := by decide
example : additional 2 4 3 = 1 := by decide
example : additional 2 4 4 = 2 := by decide
example : displayMargin 4 3 2 4 3 = 1 := by decide
example : displayMargin 4 3 2 4 4 = -2 := by decide
