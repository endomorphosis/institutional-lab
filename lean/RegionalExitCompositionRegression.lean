import RegionalExitComposition

open RegionalExitComposition

-- 50 movers of each type. Exposure is in half units; owner loss in fortieths.
def leastLoss (y : Nat) : Nat := 2400 + 3 * weighted y 1 2 (lower y 50 0)
def mostLoss (y : Nat) : Nat := 2400 + 3 * weighted y 1 2 (upper y 0 50)
example : leastLoss 67 = 2703 ∧ mostLoss 67 = 2901 := by decide
example : lower 67 50 0 = 17 ∧ upper 67 0 50 = 50 := by decide
example : leastLoss 77 < 2800 ∧ 2800 < leastLoss 78 := by decide
example (y : Nat) : 2800 < leastLoss y ↔ 78 ≤ y := by
  unfold leastLoss weighted lower
  omega
