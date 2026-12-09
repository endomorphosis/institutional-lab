import ChargeEnforcementCoverage

open ChargeEnforcementCoverage

example : (69 : Nat) + 461 = 530 ∧ 126 + 484 = 610 := by decide

example : (∃ extra : Nat, extra ≤ 4 ∧ (2 + extra) * 5 < 3 * 7) ∧
    (∃ extra : Nat, extra ≤ 4 ∧ 3 * 7 < (2 + extra) * 5) :=
  rank_can_reverse 2 4 7 3 5 (by decide) (by decide)
