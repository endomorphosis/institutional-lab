import SharedReceiptStake
open SharedReceiptStake

-- Units here are forty times the expected payoff: two unit scalings and /20 events.
example : 100 - (loss 8 8 8 8 8 - loss 8 8 1 1 1) = (44 : Int) := by decide
example : 100 - (loss 8 8 8 8 0 - loss 8 8 1 1 0) = (-12 : Int) := by decide
example : 100 - (loss 8 8 8 8 8 - loss 8 8 1 1 0) = (52 : Int) := by decide
example : 100 - (loss 8 8 8 8 0 - loss 8 8 1 1 1) = (-20 : Int) := by decide
example : minJoint 20 16 12 = 8 := by decide
example : maxJoint 16 12 = 12 := by decide
example : 2000 - (loss 8 8 160 160 64 - loss 8 8 20 20 1) = (264 : Int) := by decide
