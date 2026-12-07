import NhsResolutionAllocation

example : max (0 : Int) (15+24-27) = 12 ∧ max 0 (15+174-180) = 9 := by decide
example : min (6 : Int) 8+min (15-6) 10=15 := by decide
example : min (15 : Int) 8=8 ∧ min 15 10=10 := by decide
example : (9 : Int)*180=60*27 := by decide
