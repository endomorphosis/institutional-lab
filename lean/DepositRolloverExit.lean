import Std

namespace DepositRolloverExit

def need (destination cost rollover : Int) : Int := destination + cost - rollover

theorem cannot_worsen_closing (cash destination cost transfer : Int)
    (h : 0 ≤ transfer) (old : need destination cost 0 ≤ cash) :
    need destination cost transfer ≤ cash := by
  unfold need at *
  omega

theorem close_conserves (cash old deduction destination cost transfer : Int) :
    cash - need destination cost transfer +
      (old - deduction - transfer) + destination + deduction + cost = cash + old := by
  unfold need
  omega

theorem cash_advantage_before_refund (cash destination cost transfer net : Int) :
    (cash - need destination cost transfer + net) -
      (cash - need destination cost 0 + net) = transfer := by
  unfold need
  omega

theorem cash_equal_after_refund (cash old deduction destination cost transfer net : Int) :
    cash - need destination cost transfer + net + (old - deduction - transfer) =
      cash - need destination cost 0 + net + (old - deduction) := by
  unfold need
  omega

end DepositRolloverExit
