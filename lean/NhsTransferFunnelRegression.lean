import NhsTransferFunnel

open InstitutionalLab.NhsTransferFunnel

example : (277 : Nat) - 70 = (277-97)+(97-70) := nested_gaps 277 97 70 (by decide) (by decide)
example : ¬ (∃ extra : Nat, extra ≤ 68 ∧ 139 ≤ 70+extra) := by
  rw [target_possible]; decide
example : (∃ x y : Nat, x ≤ 42 ∧ y ≤ 27 ∧ 139 = 70+x+y) := by
  apply (joint_sharp 70 42 27 139).mpr
  decide
example : ¬ (∀ extra : Nat, extra ≤ 180 → 139 ≤ 70+extra) := by
  rw [target_guaranteed]; decide
