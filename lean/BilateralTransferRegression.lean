import BilateralTransfer

example : BilateralBrierBounds.scaledOneHot 20000 (49*(20000*20000)) 1000000 =
    980000000000 := by
  exact BilateralTransfer.uniform_anchor 49 20000

example (left right : Int) (h : left-right ≤ -3) : left < right :=
  BilateralTransfer.beats_when_upper_negative left right (-3) h (by decide)
