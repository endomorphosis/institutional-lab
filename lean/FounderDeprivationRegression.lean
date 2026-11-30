import FounderDeprivation
open FounderDeprivation

-- Opposite signs across endpoints can reverse the weighted comparison.
example : scaledHarm 10 0 3 (-2) = -20 := by decide
example : scaledHarm 10 10 3 (-2) = 30 := by decide
