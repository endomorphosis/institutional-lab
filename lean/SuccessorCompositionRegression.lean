import SuccessorComposition

open SuccessorComposition

-- Two synthetic endpoints, not archive-derived margins.
example : mixed 12 2 (-2) 10 = 0 := by decide
example : 0 < mixed 12 3 (-2) 10 := by decide
example : mixed 12 1 (-2) 10 < 0 := by decide

-- A positive equal-group mean can coexist with a negative group margin.
example : 0 < mixed 2 1 (-2) 10 ∧ (-2 : Int) < 0 := by decide
