import Std

namespace LevyDisciplineHorizon

/-- Required sign for a stationary tail with discount p/m and initial
    transient-versus-durable gap difference difference > 0. -/
theorem infinite_crossover (difference tail p m : Nat) (hp : p < m) :
    difference * (m-p) < tail*p ↔ difference*m < (difference+tail)*p := by
  rw [Nat.mul_sub, Nat.add_mul]
  have h := Nat.mul_le_mul_left difference (Nat.le_of_lt hp)
  omega

theorem infinite_crossover_tie (difference tail p m : Nat) (hp : p < m) :
    difference * (m-p) = tail*p ↔ difference*m = (difference+tail)*p := by
  rw [Nat.mul_sub, Nat.add_mul]
  have h := Nat.mul_le_mul_left difference (Nat.le_of_lt hp)
  omega

theorem finite_tail_monotone (first tail lo hi : Nat) (h : lo ≤ hi) :
    first + tail*lo ≤ first + tail*hi :=
  Nat.add_le_add_left (Nat.mul_le_mul_left tail h) first

theorem larger_tail_preserves_strict_order (transient first tail lo hi : Nat)
    (h : lo ≤ hi) (hstrict : transient < first + tail*lo) :
    transient < first + tail*hi :=
  Nat.lt_of_lt_of_le hstrict (finite_tail_monotone _ _ _ _ h)

/-- Nonnegative exposure times a public loss has sharp product corners
    when both components can vary independently between their endpoints. -/
theorem owner_loss_corners (publicLo public publicHi exposureLo exposure exposureHi : Nat)
    (hp₁ : publicLo ≤ public) (hp₂ : public ≤ publicHi)
    (hx₁ : exposureLo ≤ exposure) (hx₂ : exposure ≤ exposureHi) :
    exposureLo * publicLo ≤ exposure * public ∧
      exposure * public ≤ exposureHi * publicHi :=
  ⟨Nat.mul_le_mul hx₁ hp₁, Nat.mul_le_mul hx₂ hp₂⟩

theorem zero_exposure_leaves_positive_gain (gain loss : Nat) (hg : 0 < gain) :
    0*loss < gain := by
  simpa using hg

end LevyDisciplineHorizon
