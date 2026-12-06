import ExpiringExitOffer
open ExpiringExitOffer

-- Half success: both menus choose to wait.
example : 2*4 < shortWaitUtility 1 10 ∧ 2*4 < liveWaitUtility 1 1 4 10 := by decide

-- Positive fallback loss reverses extraction to restraint, doubled units.
example : (2*5 - shortLoss 1 8 = 2) ∧ (2*5 - liveLoss 1 1 4 8 = -2) := by decide

-- Negative fallback loss reverses restraint to extraction, doubled units.
example : (2*3 - shortLoss 1 8 = -2) ∧ (2*3 - liveLoss 1 1 (-4) 8 = 2) := by decide

-- The two-fifths short deadline is an exact resident decision tie.
example : (5*4 = shortWaitUtility 2 10) ∧ (5*4 < liveWaitUtility 2 3 4 10) := by decide

example : liveWaitUtility 1 1 4 4 = 2*4 := by decide
