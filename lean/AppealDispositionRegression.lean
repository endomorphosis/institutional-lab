import AppealDisposition

example : (3395+1742+305 : Int) - (3395+1742+390+35+71) = (305-390) - (35+71) :=
  AppealDisposition.approval_carry_forward 1742 390 35 71 3395 305

example : (390+305 : Int) = 695 ∧ (305-390 : Int) = -85 := by decide
