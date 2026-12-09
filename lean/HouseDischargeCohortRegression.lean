import HouseDischargeCohort
open HouseDischargeCohort

example : minYea 389 = 260 ∧ ¬ Suspension 259 130 ∧ Suspension 260 129 := by decide
example : minYea 402 = 268 ∧ ¬ Suspension 267 135 ∧ Suspension 268 134 := by decide
example : Suspension 2 1 ∧ ¬ Suspension 1 1 ∧ ¬ Suspension 0 0 := by decide
example : pooled ⟨false,false,false,false,false⟩ = false := by decide
example : direct ⟨true,true,false,true,true⟩ = false ∧
    pooled ⟨true,true,false,true,true⟩ = true := by decide
example : direct ⟨true,true,true,true,false⟩ = true ∧
    pooled ⟨true,true,true,true,false⟩ = true := by decide
example : ¬ Suspension 218 171 ∧ Suspension 218 109 := by decide
