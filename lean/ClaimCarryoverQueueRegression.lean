import ClaimCarryoverQueue

open ClaimCarryoverQueue

example : step 0 0 5 < step 10 0 5 := by decide
example : step 0 (8+0) (5+5) < step 0 8 5 + step 0 0 5 := by decide
example : step 4 1 5 = 0 := by decide
