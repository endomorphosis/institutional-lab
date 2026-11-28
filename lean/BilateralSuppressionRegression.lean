import BilateralSuppression

open BilateralSuppression

example : suppressedMass [(some 0, 0), (none, 7), (some 4, 4), (none, 2)] = 9 :=
  residual_mass [(some 0, 0), (none, 7), (some 4, 4), (none, 2)] 13
    (by exact ⟨rfl, rfl, trivial⟩) rfl

example : ¬ agrees [(some 0, 1)] := by
  intro h
  have bad := published_zero_fixes_cell 1 [] h
  cases bad

example : agrees [(none, 1)] := trivial
