import FounderSeedLeverage
open FounderSeedLeverage

example : (([-8, -2] : List Int) ++ [15]).sum = -10 + 15 := by decide
example : (0 : Int) < 5 ∧ (5 : Int) - 15 < 0 :=
  ((deletion_reversal 5 15).1).mpr (by decide)
example : (5 : Int) - 15 ≤ 5 - 3 ∧ (5 : Int) - 3 ≤ 5 - (-8) :=
  retained_bounds 5 3 (-8) 15 (by decide) (by decide)
