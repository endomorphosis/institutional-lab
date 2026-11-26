import RegionalExitRouting

open RegionalExitRouting

-- Common denominator 20: inside loss 12, outside additional loss 3, gain 1400.
example : ownerLoss 100 12 3 (high 100 50) < 1400 := by decide
example : 1400 < ownerLoss 100 12 3 (low 100 20) := by decide
example : ownerLoss 100 12 3 (low 100 50) < 1400 ∧
    1400 < ownerLoss 100 12 3 (high 100 80) := by decide
example (y : Nat) : 1400 < ownerLoss 100 12 3 y ↔ 67 ≤ y := by
  unfold ownerLoss
  omega
