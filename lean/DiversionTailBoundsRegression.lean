import DiversionTailBounds
open DiversionTailBounds

-- A delayed loss uses the same absolute budget but is less costly in present value.
example :
    weighted [(1, 0), (2, 0), (1, 2)] ≤ weighted [(1, 2), (2, 0), (1, 0)] := by
  exact weighted_mono [(1, 0, 2), (2, 0, 0), (1, 2, 0)] (by simp [prefixDominates])

-- Multiply the seven-tick value and the first omitted unit loss by 10^7.
example : (0 : Int) < 846100 ∧ (846100 : Int) - 4782969 < 0 ∧ 0 < (10000000 : Int) - 4782969 := by decide
