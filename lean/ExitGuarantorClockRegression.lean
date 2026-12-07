import ExitGuarantorClock

-- Common probability scale 4: both p = 1/4, late margin +1/2.
example : (8 : Int) - (6 + 4*(1-0)) = -2 := by decide
example : (8 : Int) - (6 + 4*(1-1)) = 2 := by decide
-- p1 = 1/2, p2 = 1/4, highest q = 1/4; negative second loss.
example : (1 : Int) - 4 = -3 := by decide
example : (1 : Int) - (4 + (-4)*(2-1)) = 1 := by decide
