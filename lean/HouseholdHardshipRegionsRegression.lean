import HouseholdHardshipRegions

open HouseholdHardshipRegions

example : ((3 + 2) * (3 * 1 * 4 + 2 * 3 * 2) -
    (3 * 1 + 2 * 3) * (3 * 4 + 2 * 2) : Int) = -24 := by
  rw [two_stratum_between]
  decide

example : ((3 + 2) * (3 * 1 * 2 + 2 * 3 * 4) -
    (3 * 1 + 2 * 3) * (3 * 2 + 2 * 4) : Int) = 24 := by
  rw [two_stratum_between]
  decide
