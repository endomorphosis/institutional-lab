import GervaisRecallJoint

open GervaisRecallJoint

example : support3 ([4, 3, 2, 1, 0] : List Nat) = 2 := by decide
example : margins [15, 15, 0, 0] = [2, 2, 2, 2] := by decide
example : ¬ (446 / 2 + 1 ≤ (105 : Nat)) ∧ ¬ ((367 : Nat) ≤ 446 / 2) := by
  exact returned_ballot_majority_not_fixed_by_range 446 105 367 (by decide) (by decide)
