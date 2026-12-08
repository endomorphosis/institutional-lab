import GervaisRecallAlignment

open GervaisRecallAlignment

example : atLeastTwo [0, 1, 2, 3] = 2 := by decide
example : (174 * 18 - 272 * 174 : Int) = -(127 * 348) := by decide
example : (169 * 18 - 272 * 169 : Int) = -(127 * 338) := by decide
