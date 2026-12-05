import FounderMealUtility

open FounderMealUtility

example : drops [5, 3, 3, 1] = [2, 0, 2, 1] := by decide
example : capSum (drops [5, 3, 3, 1]) 9 = 12 := by decide
example : capSum (drops [5, 3, 3, 1]) 2 = 8 := by decide
example : ¬ Diminishing [5, 2, 3] := by simp [Diminishing, headSlope]
example : weighted [(2, -1), (3, 4)] = 10 := by decide
