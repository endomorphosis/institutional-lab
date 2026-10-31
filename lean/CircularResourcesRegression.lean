import CircularResources
open CircularResources

example : 7 * 2 + 7 * (3 - 2 : Int) = 7 * 3 := yieldResidue 7 2 3
example : cohortStep 2 [2, 2, 2, 2] = [2, 2, 2, 2] := by decide
example : ¬ (4 : Nat) ≤ 3 := excessiveLeakBlocksService 10 3 7 4 7 1 (by decide) (by decide) (by decide)
-- Reject the false inference that positive heat forces material depletion.
example : ∃ m : Nat, m = 3 ∧ 0 < m := ⟨3, rfl, by decide⟩
