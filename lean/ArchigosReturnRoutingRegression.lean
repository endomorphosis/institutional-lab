import ArchigosReturnRouting

open ArchigosReturnRouting

example : ((15 - 10 + (17 - 8)) + (8 - 10 + (17 - 15)) : Int) = 14 := by
  rw [symmetric_decomposition]
  decide

example : ((4 - 4 + (9 - 9) : Int) = 0) ∧ ((9 - 9 - 4 + 4 : Int) = 0) :=
  agreement_has_zero_routing 4 4 9 9 rfl rfl
