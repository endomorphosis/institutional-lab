import Std

namespace MatchedExitOversight

/-- Each equally weighted channel deters exactly one state when its two
consequences straddle the gain; swapping the consequences preserves the
sum but switches the state in which extraction is profitable. -/
theorem swap_preserves_sum_switches_state (gain small large : Int)
    (lo : small < gain) (hi : gain < large) :
    small+large = large+small ∧
    (0 < gain-small ∧ gain-large < 0) ∧ (gain-large < 0 ∧ 0 < gain-small) := by
  omega

/-- At fixed population and baseline loss, each additional move reduces
the total cohort loss if the move recovers a positive amount of utility. -/
theorem more_exit_reduces_loss (base relief few many : Int)
    (r : 0 < relief) (m : few < many) :
    base-relief*many < base-relief*few := by
  have h := Int.mul_lt_mul_of_pos_left m r
  omega

/-- Monitoring can be funded while implementation is not; the two
budget conditions are not equivalent. -/
theorem funds_signal_not_response (cost response budget : Int)
    (h : cost ≤ budget ∧ budget < cost+response) :
    cost ≤ budget ∧ ¬ cost+response ≤ budget := by omega

end MatchedExitOversight
