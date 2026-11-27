import Std

namespace LibraryLoanAwards

/-- Model of one published cents figure under a fixed pool, as a
cross-multiplied half-up interval, with denominator > 0 for x ≥ 0. -/
def compatible (loans : Int) : Prop :=
  (2*71298-1)*(2626241+loans) ≤ 2*35181900*loans ∧
    2*35181900*loans < (2*71298+1)*(2626241+loans)

theorem inferred_count_unique (loans : Int) :
    compatible loans ↔ loans = 5333 := by
  unfold compatible
  omega

/-- A larger weight raises a provider's proportional share when the
rest of the pool retains positive weight. Does not assert changed supply. -/
theorem own_weight_share_strict (before after others : Int)
    (hb : before < after) (ho : 0 < others) :
    before*(after+others) < after*(before+others) := by
  have h := Int.mul_lt_mul_of_pos_right hb ho
  simp only [Int.mul_add]
  rw [Int.mul_comm after before]
  omega

/-- The matched two-pool unrounded model budgets exactly the two pools
when the denominators represent their corresponding total weights. -/
theorem matching_pool_numerators (pool gross bonus : Int) :
    pool * gross * bonus + pool * bonus * gross =
      (pool+pool) * (gross*bonus) := by
  simp only [Int.add_mul, Int.mul_assoc]
  rw [Int.mul_comm bonus gross]

end LibraryLoanAwards
