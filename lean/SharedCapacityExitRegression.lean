import SharedCapacityExit
open SharedCapacityExit

-- A lower contrast for one origin can accompany an increase in its own meals.
example : 15 < (19 : Int) ∧ capacityExit 12 15 18 19 = -2 := by decide
example : capacityExit 10 11 13 14 = 0 := by decide
example : capacityExit 12 15 18 19 - capacityExit 10 11 13 14 = -2 := by decide
