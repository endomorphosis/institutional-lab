import PortabilityAdminFee

open PortabilityAdminFee

example : cents 5000 4000 85000 = 3400 := by decide
example : cents 0 4000 85000 = 0 := by decide
example : cents 10 5 90000 = 5 := by decide
example : scheduled false 6059 4205 85000 = 0 := by decide
