import HoldChoice
open HoldChoice

example : earlyHold 1 2 6 4 = 10 ∧ lateHold 1 6 < direct 2 4 := by decide
example : lateHold 2 6 = direct 3 4 := by decide
example : lateHold 3 6 > direct 4 4 := by decide
example : margin 15 8 5 5 = 15 ∧ margin 15 8 5 3 = -1 := by decide
