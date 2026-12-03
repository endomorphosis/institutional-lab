import BankPassThrough

open BankPassThrough

-- Units: ten thousand dollars, the published $0.01 million grid.
example (x : Int) :
    (∃ y : Int, 0 ≤ y ∧ y ≤ 89727 ∧ HitsHalf 3312168 x y) ↔ 1566357 ≤ x := by
  rw [possible_half_iff 3312168 x 89727 (by decide)]
  unfold HitsHalf
  omega

example (x : Int) :
    (∀ y : Int, 0 ≤ y → y ≤ 89727 → HitsHalf 3312168 x y) ↔ 1656084 ≤ x := by
  rw [guaranteed_half_iff 3312168 x 89727 (by decide)]
  unfold HitsHalf
  omega

example : ∃ y : Int, 0 ≤ y ∧ y ≤ 89727 ∧ HitsHalf 3312168 1566357 y :=
  ⟨89727, by decide, by decide, by unfold HitsHalf; decide⟩

example : ¬ HitsHalf 3312168 1566357 89726 := by unfold HitsHalf; decide
