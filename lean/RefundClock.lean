import Std

namespace RefundClock

def available (wallet held : Nat) (timely : Bool) : Nat :=
  if timely then wallet else wallet - held

def outstanding (held : Nat) (timely : Bool) : Nat :=
  if timely then 0 else held

def beforeCutoff (settle cutoff : Nat) (inclusive : Bool) : Prop :=
  if inclusive then settle ≤ cutoff else settle < cutoff

def margin (gain loss leaveRestraint leaveExtraction : Int) : Int :=
  gain - loss * (leaveExtraction - leaveRestraint)

theorem affordability_changes_iff (wallet held price : Nat) :
    (price ≤ available wallet held true ∧ ¬ price ≤ available wallet held false) ↔
      wallet - held < price ∧ price ≤ wallet := by
  simp [available]
  omega

theorem payment_ledger (wallet held paid : Nat) (timely : Bool)
    (heldValid : held ≤ wallet) (funded : paid ≤ available wallet held timely) :
    (available wallet held timely - paid) + outstanding held timely + paid = wallet := by
  cases timely <;> simp [available, outstanding] at * <;> omega

theorem cutoff_equality (cutoff : Nat) (inclusive : Bool) :
    beforeCutoff cutoff cutoff inclusive ↔ inclusive = true := by
  cases inclusive <;> simp [beforeCutoff]

theorem delivery_does_not_make_late_cash_timely (delivery settle cutoff : Nat)
    (delivered : delivery ≤ cutoff) (late : cutoff < settle) :
    beforeCutoff delivery cutoff true ∧ ¬ beforeCutoff settle cutoff true := by
  simp [beforeCutoff]
  omega

theorem margin_equal_exit (gain loss exit : Int) :
    margin gain loss exit exit = gain := by
  simp [margin]

theorem exclusive_exit_reversal (gain loss : Int) :
    (margin gain loss 0 1 < 0 ∧ 0 < margin gain loss 0 0) ↔
      0 < gain ∧ gain < loss := by
  simp [margin]
  omega

theorem strict_loss_tie (gain : Int) :
    margin gain gain 0 1 = 0 := by
  simp [margin]

end RefundClock
