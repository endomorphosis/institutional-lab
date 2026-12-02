import J2JScopeShrinkage

open J2JScopeShrinkage

example : (8 + (-2 : Int)) * (8 + (-2)) - 8 * 8 = (-2) * (8 + 8 + (-2)) :=
  square_difference 8 (-2)

-- Positive slope: no positive blend weight can improve.
example (w : Int) (hw : 0 < w) : 0 ≤ w * (10 * 3 + w * 4) :=
  nonnegative_slope_no_gain w 10 3 4 hw (by decide) (by decide) (by decide)

-- Negative slope: a small blend improves, even when full scope worsens.
example : (1 : Int) * (10 * (-1) + 1 * 4) < 0 := by decide
example : (0 : Int) < 10 * (10 * (-1) + 10 * 4) := by decide
