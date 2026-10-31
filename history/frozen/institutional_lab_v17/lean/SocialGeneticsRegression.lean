import SocialGenetics
open SocialGenetics

-- p=1/5 and a partial five-factor gate: exact numerator over 10^6.
example :
    let g : HelpGate := ⟨5,10,8,5,9⟩
    ValidGate 10 g ∧ gateNumerator g = 18000 ∧
      conditionalHelp 10 2 g = 344000 ∧ 0 < 10*gateDenominator 10 := by
  unfold ValidGate
  decide

-- Fully expressed help saturates at one, but never pushes a probability above one.
example :
    conditionalHelp 10 0 ⟨10,10,10,10,10⟩ = 1000000 ∧
    conditionalHelp 10 7 ⟨10,10,10,10,10⟩ = 1000000 := by decide

-- Expression/recognition absence removes the increment, not cultural baseline help.
example :
    conditionalHelp 10 3 ⟨0,10,10,10,10⟩ = 300000 ∧
    conditionalHelp 10 3 ⟨10,10,0,10,10⟩ = 300000 := by decide

-- Symmetric error below chance discriminates by cue; exactly chance is neutral.
example :
    let g : HelpGate := ⟨5,10,8,5,0⟩
    conditionalHelp 10 2 {g with matched := 9} = 344000 ∧
    conditionalHelp 10 2 {g with matched := 1} = 216000 ∧
    conditionalHelp 10 2 {g with matched := 10-5} =
      conditionalHelp 10 2 {g with matched := 5} := by decide

-- Above-chance error reverses targeting, not merely weakens its magnitude.
example :
    let g : HelpGate := ⟨10,10,10,10,0⟩
    conditionalHelp 10 2 {g with matched := 10-8} <
      conditionalHelp 10 2 {g with matched := 8} := by decide

-- Same cue permits falsebeard receipt despite opposite help and ancestry labels.
example :
    let g : HelpGate := ⟨10,10,10,10,0⟩
    let helper : Recipient := ⟨true,true,7⟩
    let falsebeard : Recipient := ⟨true,false,99⟩
    helper.helpingAllele ≠ falsebeard.helpingAllele ∧
    targetHelp 10 1 2 g true helper = targetHelp 10 1 2 g true falsebeard := by decide

-- Benefits/costs are explicit assumptions, not the recipient's hidden help allele.
example :
    let linked : MarkerContest := ⟨10,10,1,8,10,2,1⟩
    helperAdvantage linked = 3400 ∧
    helperAdvantage {linked with association := 2} = -1400 ∧
    helperAdvantage {linked with error := 4} = -1400 := by decide

-- Recognition maintenance can reverse the payoff comparison even at fixed cues.
example :
    let m : MarkerContest := ⟨10,10,1,8,10,2,1⟩
    0 < helperAdvantage m ∧ helperAdvantage {m with recognitionCost := 5} < 0 := by decide

-- Exact threshold equality is indifference; no strict winner is inferred.
example : helperAdvantage ⟨10,10,0,5,10,3,2⟩ = 0 := by decide

-- No expression means no auxiliary-game effect, irrespective of its signed return.
example :
    helperAdvantage ⟨10,0,0,8,100,1,0⟩ = 0 ∧
    helperAdvantage ⟨10,0,10,-8,100,1,9⟩ = 0 := by decide

-- Existing exchange map reduces association, with fixed scale N^2=16.
example :
    let h : Coevolution.HaplotypeCounts := ⟨2,0,0,2⟩
    let m : MarkerContest := ⟨16,16,2,Coevolution.linkageNumerator h,8,1,0⟩
    helperAdvantage m = 2048 ∧
    helperAdvantage {m with association :=
      Coevolution.linkageNumerator (Coevolution.reciprocalExchange h 1)} = -4096 := by decide

-- Above-chance error violates the sign hypothesis of recombination monotonicity.
example :
    let h : Coevolution.HaplotypeCounts := ⟨2,0,0,2⟩
    let m : MarkerContest := ⟨16,16,12,Coevolution.linkageNumerator h,8,1,0⟩
    helperAdvantage m <
      helperAdvantage {m with association := Coevolution.linkageNumerator (Coevolution.reciprocalExchange h 1)} := by decide

-- State action follows its franchise; the score vector alone is not enough.
example :
    ¬ authorized [⟨1,3⟩,⟨1,-1⟩,⟨1,-2⟩] ∧
    authorized [⟨6,3⟩,⟨2,-1⟩,⟨2,-2⟩] ∧
    authorized [⟨0,-999⟩,⟨6,3⟩,⟨2,-1⟩,⟨2,-2⟩] := by decide

-- Abstention/ties are not approvals, and an empty electorate cannot authorize.
example :
    ¬ authorized [] ∧ ¬ authorized [⟨1,1⟩,⟨1,-1⟩] ∧
    ¬ authorized [⟨3,0⟩] := by decide

-- Holding phenotypic channels fixed at zero does NOT neutralize a direct fitness path.
example :
    expressedScore 5 0 1 = expressedScore 5 0 0 ∧
    Coevolution.upMass 10 1 2 ≠ Coevolution.downMass 10 1 1 := by decide

-- Private utility can be positive while expected one-generation allele drift is negative.
example :
    let p : Resistance.Participation := ⟨10,8,3,10,1,2,2,3,1⟩
    Resistance.marginalUtility p = 40 ∧
    Coevolution.upMass 10 1 1 = 9 ∧ Coevolution.downMass 10 1 2 = 18 ∧
    Coevolution.transitionDenom 10 1 1 2 = 190 := by decide

-- Exploitation is a score increment; zero expression removes it. It is not a success probability.
example :
    exploitationIncrement 10 4 10 10 10 1 = 36000 ∧
    exploitationIncrement 10 4 10 10 10 9 = 4000 ∧
    exploitationIncrement 10 4 0 10 10 1 = 0 := by decide

-- Higher resistance disposition is not a free reward when the actor is nonpivotal.
example :
    let p : Resistance.Participation := ⟨10,8,8,10,0,0,1,0,0⟩
    Resistance.marginalUtility p = -10 ∧
    Resistance.marginalUtility {p with publicBenefit := 1000} = -10 := by decide

-- Pivotality 1/10 multiplies a benefit increment 20 into only 2 units of expected value.
example :
    let p : Resistance.Participation := ⟨10,3,2,10,0,0,1,0,0⟩
    Resistance.marginalUtility p = 0 ∧
    Resistance.marginalUtility {p with publicBenefit := 30} = 20 := by decide

-- Actual defense costs can either be worthwhile or exceed avoided loss.
example :
    paidDefenseUtility 10 8 3 10 2 = 30 ∧
    paidDefenseUtility 10 8 3 10 6 = -10 ∧
    paidDefenseUtility 10 8 8 100 1 = -10 := by decide
