import Std

namespace LibraryLoanAggregation

def pos (n : Int) : Int := max 0 n

theorem floor_after_add_le (a b : Int) : pos (a+b) ≤ pos a + pos b := by
  simp only [pos]
  omega

/-- Grouping any one list before flooring cannot increase its bonus weight. -/
theorem floor_after_group_le (xs : List Int) :
    pos xs.sum ≤ (xs.map pos).sum := by
  induction xs with
  | nil => decide
  | cons x rest ih =>
    simp only [List.sum_cons, List.map_cons]
    exact Int.le_trans (floor_after_add_le x rest.sum) (Int.add_le_add_left ih (pos x))

/-- Exactly the smaller of the within-label positive and negative piles cancels. -/
theorem weight_removed_is_overlap (p n : Int) :
    p-pos (p-n) = min p n := by
  simp only [pos]
  omega

/-- Cleared numerator for changing original weight x and total W to x-l and W-L. -/
theorem bonus_delta_numerator (x l W L : Int) :
    (x-l)*W-x*(W-L) = x*L-l*W := by
  simp only [Int.mul_sub, Int.sub_mul]
  omega

theorem unchanged_positive_weight_gains (x W L : Int) (hx : 0 < x) (hl : 0 < L) :
    0 < x*W-x*(W-L) := by
  have h := bonus_delta_numerator x 0 W L
  simp at h
  rw [h]
  exact Int.mul_pos hx hl

theorem fixed_pool_delta_cancels (W L : Int) :
    W*L-L*W = 0 := by
  rw [Int.mul_comm W L, Int.sub_self]

/-- The gross pool has a common denominator, so grouping only adds weights. -/
theorem gross_additive_numerator (pool a b : Int) :
    pool*(a+b) = pool*a + pool*b := Int.mul_add _ _ _

end LibraryLoanAggregation
