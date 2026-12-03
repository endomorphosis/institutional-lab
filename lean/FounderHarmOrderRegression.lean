import FounderHarmOrder

open FounderHarmOrder

-- Pooled signed counts against resident vote.
example : ∀ x y z : Int, 0 ≤ x → 0 ≤ y → x ≤ z → y ≤ z →
    score (-36) (-44) (-16) x y z ≤ 0 :=
  (nonpositive_iff (-36) (-44) (-16)).2 (by decide)

-- Two monotone scoring witnesses against hereditary.
example : score (-23) 28 46 1 1 1 = -41 := by decide
example : score (-23) 28 46 0 0 1 = 46 := by decide

-- Checking both marginal harms alone can miss an increase in either.
example : score (-1) (-1) (-3) 1 1 1 = 1 := by decide
