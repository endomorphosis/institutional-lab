import HouseholdHardshipCompletion

open HouseholdHardshipCompletion

example : (4 : Int)*3 - 2*1 ≤ (4 + 1)*3 - (2 - 1)*1 :=
  move_to_neither 4 2 1 3 1 (by decide) (by decide) (by decide)

example : (4 : Int)*3 - 2*1 ≤ 4*(3 + 1) - 2*(1 - 1) :=
  move_to_both 4 2 1 3 1 (by decide) (by decide) (by decide)

example : (4 : Int)*(4*4) + (4-4)*(4-4) = (4+4)*(4+4) :=
  balanced_product 4 4
