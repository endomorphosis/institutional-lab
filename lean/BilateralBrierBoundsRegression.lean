import BilateralBrierBounds

open BilateralBrierBounds

example : scaledOneHot 40 19200 1000 - scaledOneHot 0 20800 1000 = -80000 := by
  rw [scaled_contrast]
  decide

example (z : Int) (lo : -317 ≤ z) (hi : z ≤ 579) :
    -634000 ≤ 2000*z ∧ 2000*z ≤ 1158000 := by
  have h := positive_scale_preserves_order (-317) z 579 0 2000 (by decide) lo hi
  simpa using h
