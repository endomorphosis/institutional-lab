import FoiaAppealBridge

open FoiaAppealBridge

example : (2586 : Int) - 470 = 2484 - (368 - 0) :=
  new_closures 470 2484 2586 368 470 0 (by decide) (by decide)

example (yes : Int) :
    (∃ extra : Int, 0 ≤ extra ∧ extra ≤ 1 ∧ yes = 131 + extra) ↔ 131 ≤ yes ∧ yes ≤ 132 := by
  exact outcome_bounds 131 338 1 0 yes
