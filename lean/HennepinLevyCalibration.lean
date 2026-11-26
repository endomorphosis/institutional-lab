import Std

namespace HennepinLevyCalibration

/-- Levy amounts are scaled to common exact integer units. -/
def fundable (target localLevy sharedLevy : Nat) : Prop :=
  target ≤ localLevy + sharedLevy

theorem residual_criterion (target localCap ceiling shared : Nat) :
    fundable target (ceiling * localCap) shared ↔
      target - shared ≤ ceiling * localCap := by
  unfold fundable
  omega

theorem ceiling_reaches_ratio (target cap shared numerator denominator : Nat) :
    fundable (denominator * target) (numerator * cap) (denominator * shared) ↔
      denominator * (target - shared) ≤ numerator * cap := by
  rw [residual_criterion, Nat.mul_sub]

theorem extra_rate_covers_weighted_loss
    (localCap localLost shared sharedLost baselineRate extraRate : Nat)
    (hl : localLost ≤ localCap) (hs : sharedLost ≤ shared) :
    fundable (baselineRate * localCap + shared)
      ((baselineRate + extraRate) * (localCap - localLost)) (shared - sharedLost) ↔
      baselineRate * localLost + sharedLost ≤ extraRate * (localCap - localLost) := by
  have h := Nat.mul_le_mul_left baselineRate hl
  unfold fundable
  rw [Nat.add_mul, Nat.mul_sub]
  omega

theorem endpoints_bound_required_local_levy
    (target shared low actual high : Nat) (hlo : low ≤ actual) (hhi : actual ≤ high) :
    target - (shared - low) ≤ target - (shared - actual) ∧
      target - (shared - actual) ≤ target - (shared - high) := by
  omega

theorem funded_at_high_loss_implies_all_funded
    (target localLevy shared actual high : Nat) (h : actual ≤ high)
    (hh : fundable target localLevy (shared - high)) :
    fundable target localLevy (shared - actual) := by
  unfold fundable at *
  omega

theorem short_at_low_loss_implies_all_short
    (target localLevy shared low actual : Nat) (h : low ≤ actual)
    (hl : ¬ fundable target localLevy (shared - low)) :
    ¬ fundable target localLevy (shared - actual) := by
  unfold fundable at *
  omega

end HennepinLevyCalibration
