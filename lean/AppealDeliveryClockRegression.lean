import AppealDeliveryClock

-- p=1/3 and L=6. Multiply expected payoffs by 3.
example : (3*5 - (1*2 + 2*6) : Int) = 1 ∧ 3*5-3*6 = -3 := by decide
example : (3*7 - (1*10 + 2*6) : Int) = -1 ∧ 3*7-3*6 = 3 := by decide

-- At p=2/5, expected value before moving is equal to expected value of waiting.
example : (10*2 : Int) = 4*5 := by decide

-- With late waiting and negative exit loss, early implementation lowers private cost.
example : (1*10 + 1*(-2) : Int) - 1*10 = -2 := by decide
