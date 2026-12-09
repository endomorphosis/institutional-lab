import HouseAgendaThreshold
open HouseAgendaThreshold

example : ¬ PivotalAddition 218 216 ∧ ¬ PivotalAddition 218 218 := by decide
example : insert 222 208 .nay = (222, 209) := by decide
example : insert 426 1 .aye = (427, 1) := by decide
example : insert 426 1 .absent = (426, 1) := by decide
example : ¬ Majority 2 2 := by decide
example : ¬ Suspension 0 0 := by decide
example : Majority 222 209 ∧ ¬ Suspension 222 209 := by decide
