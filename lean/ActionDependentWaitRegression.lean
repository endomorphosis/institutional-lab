import ActionDependentWait

open ActionDependentWait

example : (19788594 : Int)*4000 = 3297*24008000 ∧
    (6289220 : Int)*1200400 = 314461*24008000 := by decide

example : 31 < (95 : Int)*1 - 60*1 := (diagonal 1 31).mpr (by decide)
example : 95*(2 : Int) - 60*4 ≤ 10 := upper_bound 4 2 3 2 10 (by decide) (by decide) (by decide)
example : 10 < 95*(4 : Int) - 60*3 := open_lower_bound 3 4 3 2 10 (by decide) (by decide) (by decide)
