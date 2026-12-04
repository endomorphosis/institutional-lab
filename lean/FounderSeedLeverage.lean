import Std

namespace FounderSeedLeverage

-- A partition into retained and deleted whole blocks adds to the full score.
theorem partition_total (kept dropped : List Int) :
    (kept ++ dropped).sum = kept.sum + dropped.sum := by
  induction kept with
  | nil => simp
  | cons row rows ih =>
    simp only [List.cons_append, List.sum_cons, ih]
    omega

-- For a given deletion count, sharp deleted-score bounds give sharp retained
-- bounds in the opposite order, with the same witnesses exchanged.
theorem retained_bounds (total dropped lo hi : Int)
    (hlo : lo ≤ dropped) (hhi : dropped ≤ hi) :
    total - hi ≤ total - dropped ∧ total - dropped ≤ total - lo := by omega

theorem retained_minimum_attained (total hi : Int) (allowed : List Int)
    (bound : ∀ d ∈ allowed, d ≤ hi) (witness : hi ∈ allowed) :
    (∃ d ∈ allowed, total - d = total - hi) ∧
    (∀ d ∈ allowed, total - hi ≤ total - d) := by
  refine ⟨⟨hi, witness, rfl⟩, ?_⟩
  intro d hd
  have h := bound d hd
  omega

-- The retained denominator is positive for a nonempty subset; its sign
-- cannot rescue a retained numerator that crosses zero.
theorem positive_denominator_preserves_sign (numerator denominator : Int)
    (positive : 0 < denominator) :
    numerator < 0 ↔ numerator * denominator < 0 := by
  constructor
  · intro hn
    have h := Int.mul_lt_mul_of_pos_right hn positive
    simpa only [Int.zero_mul] using h
  · intro hn
    by_cases h : numerator < 0
    · exact h
    · have nonneg : 0 ≤ numerator := by omega
      have product := Int.mul_nonneg nonneg (Int.le_of_lt positive)
      omega

theorem deletion_reversal (total dropped : Int) :
    ((0 < total ∧ total - dropped < 0) ↔ (0 < total ∧ total < dropped)) ∧
    ((total < 0 ∧ 0 < total - dropped) ↔ (total < 0 ∧ dropped < total)) := by omega

end FounderSeedLeverage
