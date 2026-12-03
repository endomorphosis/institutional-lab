import CrosswalkSupport

open CrosswalkSupport

example : totalPlans 298 236 4007 = 4541 ∧ 298 + 236 = 534 := by decide

example : ¬ strictMajority 1 2 ∧ strictMajority 3 2 :=
  row_multiplicity_reverses_majority 3 (by decide)

-- The observed row share is above even the equal-plan upper share.
example : (12674 : Nat) * 4541 > 534 * 106427 := by decide

-- Restricting the published sample to non-Illinois plans changes that ordering.
example : (298 : Nat) * 102658 < 12674 * 4194 ∧
    (12674 : Nat) * 4194 < 534 * 102658 := by decide
