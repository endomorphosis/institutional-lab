import HouseholdHardship

example : (3 : Int) * (80 + 7 + 10 + 3) - (7 + 3)*(10 + 3) = 170 := by
  decide

example : (0 : Int) * (80 + 7 + 10 + 0) - (7 + 0)*(10 + 0) = -70 := by
  decide

example : (20 : Int) ≤ 20 + 4 ∧ (20 : Int) + 4 ≤ 20 + 7 :=
  HouseholdHardship.missing_joint_bounds 20 7 4 (by decide) (by decide)
