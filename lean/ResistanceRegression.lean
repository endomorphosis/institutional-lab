import Resistance
open Resistance

-- Positive marginal utility, with both action-conditional sanctions charged.
example :
    let p : Participation := ⟨10,8,3,10,1,2,2,3,1⟩
    ValidParticipation p ∧ joinUtility p = 60 ∧ abstainUtility p = 20 ∧
      marginalUtility p = 40 := by
  unfold ValidParticipation
  decide

-- Large sanctions common to both actions do not create extra deterrence.
example :
    let p : Participation := ⟨7,2,2,100,0,0,1,11,11⟩
    ValidParticipation p ∧ joinUtility p = 116 ∧ abstainUtility p = 123 ∧
      marginalUtility p = -7 := by
  unfold ValidParticipation
  decide

-- Small positive pivotality is not the full public benefit.
example :
    let p : Participation := ⟨100,1,0,100,0,0,2,0,0⟩
    ValidParticipation p ∧ marginalUtility p = -100 := by
  unfold ValidParticipation
  decide

-- Neither success monotonicity nor a favorable value of success is assumed.
example :
    let p : Participation := ⟨10,0,5,4,0,0,0,0,0⟩
    let rentier : Participation := ⟨10,5,0,-4,0,0,0,0,0⟩
    ValidParticipation p ∧ marginalUtility p = -20 ∧
      ValidParticipation rentier ∧ marginalUtility rentier = -20 := by
  unfold ValidParticipation
  decide

-- Equality is indifference, not strictly profitable participation.
example :
    let p : Participation := ⟨10,2,0,5,0,0,1,0,0⟩
    ValidParticipation p ∧ marginalUtility p = 0 ∧ joinUtility p = abstainUtility p := by
  unfold ValidParticipation
  decide

-- If one participant is sufficient, the all-abstain threshold profile can fail Nash.
example : ¬ Nash (homogeneousThreshold 1 6 2) noParticipation := by
  unfold Nash
  decide

-- Raising the threshold changes which coalition is sufficient, not only its label.
example :
    homogeneousThreshold 3 6 2 0 firstPair < homogeneousThreshold 3 6 2 0 noParticipation ∧
      Nash (homogeneousThreshold 3 6 2) allParticipate ∧
      StrictCoalitionImprovement (homogeneousThreshold 3 6 2) noParticipation allParticipate := by
  constructor
  · decide
  · constructor
    · unfold Nash
      decide
    · constructor
      · exact ⟨0, by decide⟩
      · decide

-- If success already obtains without participation, positive cost favors abstention.
example : Nash (homogeneousThreshold 0 6 2) noParticipation := by
  unfold Nash
  decide

-- Wages redistribute; only the two explicitly consumed costs lower the total.
example :
    let s : Stocks := ⟨20,4,1⟩
    FeasibleSettlement s 5 2 6 3 2 ∧
      (settle s 5 2 6 3 2).residents = 11 ∧
      (settle s 5 2 6 3 2).ruler = 5 ∧
      (settle s 5 2 6 3 2).enforcers = 4 ∧
      stockTotal (settle s 5 2 6 3 2) = stockTotal s-5 := by
  unfold FeasibleSettlement
  decide

-- An algebraic update can overdraw the treasury; feasibility must be checked.
example :
    let s : Stocks := ⟨20,0,0⟩
    ¬ FeasibleSettlement s 0 0 1 0 0 ∧ (settle s 0 0 1 0 0).ruler = -1 := by
  unfold FeasibleSettlement
  decide
