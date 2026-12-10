import LcffAidVintage
open LcffAidVintage
example : net 100 30 20 = 50 ∧ net 105 30 35 = 40 := by decide
example : net 100 70 40 = 0 ∧ floorLift 100 70 40 = 10 := by decide
example : net 1011798041 93648395 284899296 = 633250350 := by decide
