import Std
namespace HoldChoice

-- n/d is B's success chance; utility scores all use the same scale d.
def earlyHold (n d b c : Int) : Int := n*b+(d-n)*c
def lateHold (n b : Int) : Int := n*b
def direct (d c : Int) : Int := d*c
def margin (gain loss extraction restraint : Int) : Int :=
  gain-loss*(extraction-restraint)

theorem early_hold_advantage (n d b c : Int) :
    earlyHold n d b c - direct d c = n*(b-c) := by
  simp [earlyHold, direct, Int.sub_mul, Int.mul_sub]
  omega

theorem early_hold_beats_direct (n d b c : Int) (pos : 0 < n) (better : c < b) :
    direct d c < earlyHold n d b c := by
  have h := Int.mul_pos pos (show 0 < b-c by omega)
  rw [← early_hold_advantage n d b c] at h
  omega

theorem late_threshold_iff (n d b c : Int) :
    lateHold n b > direct d c ↔ n*b > d*c := by
  rfl

theorem early_fallback_addition_nonnegative (n d b c : Int)
    (bound : n ≤ d) (positiveFallback : 0 ≤ c) :
    lateHold n b ≤ earlyHold n d b c := by
  have h := Int.mul_nonneg (show 0 ≤ d-n by omega) positiveFallback
  unfold earlyHold lateHold
  omega

theorem direct_substitution_preserves_exit_mass (n d : Int) :
    n+(d-n)=d := by
  omega

theorem margin_equal_exit (gain loss mass : Int) :
    margin gain loss mass mass = gain := by
  simp [margin]

theorem margin_clock_change (gain loss eEarly eLate rEarly rLate : Int) :
    margin gain loss eLate rLate - margin gain loss eEarly rEarly =
    loss*((rLate-rEarly)-(eLate-eEarly)) := by
  simp [margin, Int.mul_sub]
  omega

theorem delay_can_strengthen_discipline
    (gain loss eEarly eLate rEarly rLate : Int)
    (positive : 0 < loss) (greaterLossUnderRestraint : rLate-rEarly < eLate-eEarly) :
    margin gain loss eLate rLate < margin gain loss eEarly rEarly := by
  have h := Int.mul_neg_of_pos_of_neg positive
    (show (rLate-rEarly)-(eLate-eEarly) < 0 by omega)
  rw [← margin_clock_change gain loss eEarly eLate rEarly rLate] at h
  omega

end HoldChoice
