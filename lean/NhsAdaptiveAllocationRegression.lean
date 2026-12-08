import NhsAdaptiveAllocation

open NhsAdaptiveAllocation

example : max (2*1+1*4 : Int) (2*3+1*1) < 2*3+1*4 := by
  exact strict_crossing_with_positive_weights 1 3 4 1 2 1 (by decide) (by decide) (by decide) (by decide)
example : max (0 : Int) 0 = 0 := by decide
example : (79 : Int) > 78 := by decide
