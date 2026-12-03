import DeprivationWeightTransfer

open DeprivationWeightRobustness (blend)
open DeprivationWeightTransfer

-- Hereditary comparison, abundant 882 and constrained 881 held out.
-- Contrasts use count numerators; the positive denominators differ by arm.
example : blend 136 51 6 (-10) = 0 ∧ blend 136 72 9 (-8) = 0 := by decide

example (w : Int) :
    ((0 < blend 136 w 6 (-10) ∧ blend 136 w 9 (-8) < 0) ∨
      (blend 136 w 6 (-10) < 0 ∧ 0 < blend 136 w 9 (-8))) ↔
    51 < w ∧ w < 72 := by
  rw [opposed_between_roots 136 w 51 72 6 (-10) 9 (-8)
    (by decide) (by decide) (by decide) (by decide)]
  omega

-- Resident-vote comparison, same split: stark at zero, not at full weight.
example : blend 2 0 (-49) (-28) < 0 ∧ 0 < blend 2 0 6 (-8) ∧
    blend 2 1 (-49) (-28) < 0 ∧ blend 2 1 6 (-8) < 0 := by decide
