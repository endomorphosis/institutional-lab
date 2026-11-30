import ExecutiveSignalSkew
open ExecutiveSignalSkew
example : lossGapTwice 2 4 4 = 8 * (-160) := by decide
example : lossGapTwice 3 3 4 = 8 * 15 := by decide
example : lossGapTwice 4 2 4 = 8 * 190 := by decide
example : lossGapTwice 70 76 76 = 0 := by decide
