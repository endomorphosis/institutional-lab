import WiFundExposure

open WiFundExposure

example : weighted (-5555) 13744 0 1 = -5555 ∧ weighted (-5555) 13744 1 1 = 8189 := by decide
example : weighted (-5555) 13744 5555 13744 = 0 := by decide
example : shortMargin 6000 10000 1 = 2000 ∧
    liveMargin 6000 10000 (-5555) 13744 0 1 = -3555 ∧
    liveMargin 6000 10000 (-5555) 13744 1 1 = 10189 := by decide
example : liveMargin 6000 10000 (-5555) 13744 3555 13744 = 0 := by decide
