import InterimEscrow

open InterimEscrow

-- Payoffs scaled by five; gain, collections and fees share this scale.
example : stay 45 0 50 = -5 ∧ escrow 45 0 50 50 33 = 12 := by decide
example : stay 55 0 50 = 5 ∧ escrow 55 0 50 10 27 = -12 := by decide
example : shortfall 20 20 20 9 = 11 ∧ shortfall 40 20 20 9 = 0 := by decide
