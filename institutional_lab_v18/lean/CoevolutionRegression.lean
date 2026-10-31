import Coevolution
open Coevolution

-- These are additional exact regression witnesses, not named theorem counts.
example :
    let c : Census := ⟨7,3⟩
    let e : GeneEvents := ⟨4,2,1,1,2,1,1,0⟩
    AdmissibleEvents c e ∧ applyEvents c e = ⟨8,5⟩ ∧
      total (applyEvents c e) = 13 := by
  unfold AdmissibleEvents
  decide

-- Two parents share one newborn's credit: integer scale 2, not double-counting.
example : priceGap 8 2 10 10 21 2 60 20 = 40 ∧
    withinNumerator 8 2 10 10 40 2 60 20 = -20000 ∧
    betweenNumerator 8 2 10 10 60 20 = 24000 ∧
    transmissionNumerator 10 10 21 2 40 2 = 0 := by decide

example : transitionDenom 4 1 19 22 = 340 ∧
    upMass 4 1 19 = 57 ∧ downMass 4 1 22 = 66 ∧
    expectedFocalCountNumerator 4 1 19 22 < 340 := by decide

example : upMass 4 1 (3*19)*transitionDenom 4 1 19 22 =
    upMass 4 1 19*transitionDenom 4 1 (3*19) (3*22) := by decide

example :
    let h : HaplotypeCounts := ⟨2,0,0,2⟩
    haplotypeTotal (reciprocalExchange h 1) = 4 ∧
    (reciprocalExchange h 1).markerOnly = 1 ∧
    (reciprocalExchange h 1).helpOnly = 1 := by decide

example :
    let p : Haplotype := ⟨true,true⟩
    let q : Haplotype := ⟨false,false⟩
    (mutatePair (inheritSplit p q true true) false false).marker =
      (mutatePair (inheritSplit p q true true) false false).help ∧
    (mutatePair (inheritSplit p q true true) false true).marker ≠
      (mutatePair (inheritSplit p q true true) false true).help := by decide
