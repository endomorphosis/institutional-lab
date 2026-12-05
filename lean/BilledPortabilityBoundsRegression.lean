import BilledPortabilityBounds
open BilledPortabilityBounds
example : adjustedGap (-50) 60 0 (-5) 5 = 0 := by decide
example : adjustedGap (-50) 61 0 (-5) 5 = 1 := by decide
example : adjustedGap 110 0 120 5 (-5) = 0 := by decide
example : adjustedGap 110 0 121 5 (-5) = -1 := by decide
