import EcologyMixModeration

open EcologyMixModeration

example : mixNumerator 17 12 (-12) 5 = 0 := by decide
example : mixNumerator 29 13 (-13) 16 = 0 := by decide
example : mixNumerator 1 1 (-8) 0 = 0 := by decide
example : mixNumerator 4 3 (-12) 5 > 0 ∧ mixNumerator 4 3 (-8) 0 < 0 := by decide
