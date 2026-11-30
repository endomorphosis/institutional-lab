import QuarterEndReserve
open QuarterEndReserve

example : reserve [12, -4, 0] = 12 := by decide
example : reserve (List.zipWith (· + ·) [12, -4, 0] [-12, 4, 0]) = 0 := by decide
example : ¬ reserve [12, -4, 0] ≤ 11 := by decide
