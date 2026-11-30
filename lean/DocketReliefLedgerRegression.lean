import DocketReliefLedger

open DocketReliefLedger

example : (7 : Nat) + 2 + 1 + (3 - 1) = 7 + 3 + 2 :=
  two_queue_conservation 7 3 7 3 2 1 2 1 (by decide) (by decide) (by decide)

example : (3 : Nat) * 3 < 3 * 12 :=
  extra_nonaged_pending_can_dilute_share 3 3 9 (by decide) (by decide)
