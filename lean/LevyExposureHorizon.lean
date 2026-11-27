import Std

namespace LevyExposureHorizon

/-- A later equally long exposure block cannot accrue more than an earlier
block when the one-period increments are nonincreasing. -/
theorem later_block_le (value : Nat → Int)
    (step : ∀ i j : Nat, i ≤ j →
      value (j+1) - value j ≤ value (i+1) - value i)
    (x y : Nat) (xy : x ≤ y) (n : Nat) :
    value (y+n) - value y ≤ value (x+n) - value x := by
  induction n with
  | zero => simp
  | succ n ih =>
    have h := step (x+n) (y+n) (by omega)
    change value (y+n+1) - value y ≤ value (x+n+1) - value x
    omega

/-- Equal weight at two symmetric horizons cannot produce a larger
expected loss than certainty at their mean. Avoids division by two. -/
theorem symmetric_lottery_le (value : Nat → Int)
    (step : ∀ i j : Nat, i ≤ j →
      value (j+1) - value j ≤ value (i+1) - value i)
    (x n : Nat) :
    value x + value (x+n+n) ≤ 2 * value (x+n) := by
  have h := later_block_le value step x (x+n) (by omega) n
  omega

/-- With strictly decreasing increments and distinct horizons, the
inequality is strict. -/
theorem symmetric_lottery_lt (value : Nat → Int)
    (step : ∀ i j : Nat, i < j →
      value (j+1) - value j < value (i+1) - value i)
    (x n : Nat) :
    value x + value (x+(n+1)+(n+1)) < 2 * value (x+(n+1)) := by
  have weak : ∀ i j : Nat, i ≤ j →
      value (j+1) - value j ≤ value (i+1) - value i := by
    intro i j h
    by_cases eq : i = j
    · subst j
      exact Int.le_refl _
    · exact Int.le_of_lt (step i j (by omega))
  have block := later_block_le value weak x (x+(n+1)) (by omega) n
  have last := step (x+n) (x+(n+1)+n) (by omega)
  simp only [Nat.add_assoc] at *
  omega

end LevyExposureHorizon
