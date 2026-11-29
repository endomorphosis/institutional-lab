import Std

namespace SuccessorCollectionDelay

/-- Scaled nonnegative discounted values; catch-up pays only at a reached date. -/
def collect (firstDateReached : Bool) (earlierArrears laterCash : Nat) : Nat :=
  if firstDateReached then earlierArrears + laterCash else 0

theorem catch_up_sandwiched (reached : Bool) (earlierNow arrears laterCash : Nat)
    (h : arrears ≤ earlierNow) :
    collect reached 0 laterCash ≤ collect reached arrears laterCash ∧
      collect reached arrears laterCash ≤ earlierNow + laterCash := by
  cases reached <;> simp [collect] <;> omega

theorem catch_up_difference (reached : Bool) (arrears laterCash : Nat) :
    collect reached arrears laterCash =
      collect reached 0 laterCash + (if reached then arrears else 0) := by
  cases reached <;> simp [collect, Nat.add_comm]

end SuccessorCollectionDelay
