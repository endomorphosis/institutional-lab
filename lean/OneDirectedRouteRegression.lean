import OneDirectedRoute

open IntegerRouteCirculation OneDirectedRoute

def observedFromAB (x : Int) : Routes := fromAB 41390 25708 30083 28240 28977 x

example (x : Int) :
    allowed 41390 25708 30083 28240 28977 x ↔ 1426 ≤ x ∧ x ≤ 27134 := by
  unfold allowed
  omega

example : score (observedFromAB 1426) = -89265 ∧
    score (observedFromAB 27134) = 64983 ∧ score (observedFromAB 16765) = 2769 := by decide

example (x : Int) (lo : 16765 - 461 ≤ x) (hi : x ≤ 16765 + 461) :
    3 ≤ score (observedFromAB x) ∧ score (observedFromAB x) ≤ 5535 := by
  have h := score_change 41390 25708 30083 28240 28977 16765 x
  change score (observedFromAB x) - 2769 = 6*(x-16765) at h
  omega

example : allowed 41390 25708 30083 28240 28977 (16765 - 462) ∧
    score (observedFromAB (16765 - 462)) = -3 := by
  unfold allowed
  decide
