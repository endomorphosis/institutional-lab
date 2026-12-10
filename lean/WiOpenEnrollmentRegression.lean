import WiOpenEnrollment

open WiOpenEnrollment

example : net 305204900 311836941 0 0 = -6632041 := by decide

example : net 66481700 624331197 0 1900600 =
    net 66481700 624271800 0 1900600 - 59397 := by decide

example : net 822400 1307600 0 0 = -485200 := by decide

example : net 71124600 71816200 0 0 = -691600 ∧ (88 : Int) - 88 = 0 := by decide
