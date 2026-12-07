import FdicBidComparability

example : (19100-16500-2600 : Int) = 0 := by decide
example : (19400-16500-2900 : Int) = 0 := by decide
example : (19400-16500-3000 : Int) < 0 := by decide
example : (4500-16500+10000 : Int) < 0 := by decide
