import QueueGateAccounting

open QueueGateAccounting

-- Identical opening and incoming sizes: one prior departure changes the gate.
example : 0 + 0 < 0 + 1 :=
  blocked_has_larger_net_inflow 10 0 1 9 0 0 10 2 11
    (by unfold Balanced; decide) (by unfold Balanced; decide) (by decide) (by decide)

-- A full site plus one incoming person fails, equality at capacity does not.
example : ¬ (10 + 1 ≤ 10) := by decide
example : 9 + 1 ≤ 10 := by decide
