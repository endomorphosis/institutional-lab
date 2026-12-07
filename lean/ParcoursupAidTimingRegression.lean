import ParcoursupAidTiming

open ParcoursupAidTiming

example : lo 18 4 15 = 1 ∧ hi 4 15 = 4 := by decide
example : score 4 8 (hi 4 7) (lo 18 8 7) = 32 := by decide
example : score 4 8 (lo 18 4 7) (hi 8 7) = -28 := by decide
example : score 4 8 (hi 4 18) (lo 18 8 18) = 0 := by decide
