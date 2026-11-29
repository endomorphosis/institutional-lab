import SuccessorCollectionDelay

open SuccessorCollectionDelay

example : collect false 4 5 = 0 := by decide
example : collect true 4 5 = 9 := by decide
example : collect true 0 5 ≤ collect true 4 5 ∧ collect true 4 5 ≤ 6 + 5 :=
  catch_up_sandwiched true 6 4 5 (by decide)
