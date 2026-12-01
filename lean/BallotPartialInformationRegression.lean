import BallotPartialInformation

-- Mixed fixture: terms scaled by 1512, in compliance/diversion order.
example : max (0 : Int) (715 - 588) + max 0 (1176 + 209) = 1512 := by decide
example : max (0 : Int) (715 + 1176) + max 0 (-588 + 209) = 1891 := by decide
example : max (0 : Int) 715 + max 0 (-588) + max 0 1176 + max 0 209 = 2100 := by decide
