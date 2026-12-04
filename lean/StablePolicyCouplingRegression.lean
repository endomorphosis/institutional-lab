import StablePolicyCoupling

open StablePolicyCoupling

example : ∀ route, margin (-11) (-7) (-12) (-8) route route = -1 :=
  common_offset _ _ _ _ _ (by decide) (by decide)
example : margin (-11) (-7) (-12) (-8) false true = 3 := by decide
example : margin (-11) (-7) (-12) (-8) true false = -5 := by decide
example : weightedSum (-11) (-7) (-12) (-8) 0 1 1 0 = -2 := by decide
