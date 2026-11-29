import LeaderFollowupBounds

open LeaderFollowupBounds

example : (-10 : Int) + (-4) ≤ -10 + (-1) ∧ (8 : Int) + (-1) ≤ 8 + 1 :=
  fix_missing_nested (-4) 1 (-1) (-10) 8 (by decide) (by decide)
