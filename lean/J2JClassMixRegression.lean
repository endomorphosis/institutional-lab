import J2JClassMix

open J2JClassMix

example : mixed 0 10 2 (-1) = -10 := by decide
example : mixed 5 10 2 (-1) = 5 := by decide
example : mixed 10 10 2 (-1) = 20 := by decide
example : mixed 5 10 2 (-1) - mixed 4 10 2 (-1) = 3 := by decide
example : mixed 4 10 2 2 = mixed 6 10 2 2 := by decide
