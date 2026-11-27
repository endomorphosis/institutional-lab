import LevyTargetReset

-- Synthetic fixture, with levy amounts scaled by ten and rates by 100.
def secondLimit (firstRateTicks : Nat) : Nat := 500 + 2*firstRateTicks

example : secondLimit 50 = 600 := by decide
example : secondLimit 40 = 580 := by decide
example : 580 - secondLimit 39 = 2 := by decide
example : 580 - min 560 560 = 20 ∧ 560 - min 560 560 = 0 := by decide
example : 580 - min 450 560 = 130 ∧ 450 - min 450 560 = 0 := by decide
