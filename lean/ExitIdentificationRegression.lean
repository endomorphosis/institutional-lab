import ExitIdentification

open ExitIdentification

example : (history ⟨false⟩ .restraint).length = 24 := by decide
example : row ⟨false⟩ .restraint 0 2 = ⟨0, 2, .destination, some 3⟩ := by decide
example : row ⟨true⟩ .restraint 0 7 = ⟨0, 7, .origin, some 3⟩ := by decide
example : row ⟨true⟩ .extraction 1 12 = ⟨1, 12, .destination, some 3⟩ := by decide
example : disciplined ⟨true⟩ 10 3 5 := by unfold disciplined; decide
example : ¬ disciplined ⟨false⟩ 10 3 5 := by unfold disciplined; decide
