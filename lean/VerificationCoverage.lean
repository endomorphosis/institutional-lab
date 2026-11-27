import Std

namespace VerificationCoverage

/-- Ordered prefixes: k selections without replacement from n labels. -/
def falling (n : Nat) : Nat → Nat
  | 0 => 1
  | k+1 => falling n k * (n-k)

theorem falling_monotone_population {a b : Nat} (h : a ≤ b) (k : Nat) :
    falling a k ≤ falling b k := by
  induction k with
  | zero => simp [falling]
  | succ k ih =>
    simpa [falling] using Nat.mul_le_mul ih (Nat.sub_le_sub_right h k)

theorem falling_pos {n k : Nat} (h : k ≤ n) : 0 < falling n k := by
  induction k with
  | zero => simp [falling]
  | succ k ih =>
    rw [falling]
    exact Nat.mul_pos (ih (by omega)) (by omega)

/-- The no-hit fraction is falling u k / falling n k for u unmarked
    labels. This compares adjacent fractions after clearing denominators;
    a probability comparison uses k+1 ≤ n for positive denominators. -/
theorem next_draw_no_hit_cross_le {u n : Nat} (h : u ≤ n) (k : Nat) :
    falling u (k+1) * falling n k ≤ falling u k * falling n (k+1) := by
  have step := Nat.mul_le_mul_left (falling u k * falling n k)
    (Nat.sub_le_sub_right h k)
  simpa [falling, Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm] using step

/-- Both-positive share among retained outcomes versus all recorded outcomes,
    after clearing denominators when the retained set is nonempty. -/
theorem censoring_cannot_reduce_apparent_both_share (unflagged one both : Nat) :
    both * (one+both) ≤ both * (unflagged+one+both) :=
  Nat.mul_le_mul_left both (by omega)

theorem published_outcome_reconciliation :
    735+824+2376 = 3935 ∧ 824+2376 = 3200 ∧ 0 < 735 := by decide

end VerificationCoverage
