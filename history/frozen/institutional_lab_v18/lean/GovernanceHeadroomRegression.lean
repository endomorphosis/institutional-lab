import GovernanceHeadroom
open GovernanceHeadroom
example : netHarvest 13 12-baselineDemand 24 1 = -3 := existingDeficit
example : ¬ baselineDemand 24 1≤netHarvest 13 12 := existingCannotCover
example : ¬ (2+2 : Int)≤3 := by decide
example : biomassStep 400=408 := by decide
example : biomassStep 428=428 := biomassFixedPoint
example : expiryStep [1,2,3,4]=[1,2,3,4] := finiteReplacementOffsets
