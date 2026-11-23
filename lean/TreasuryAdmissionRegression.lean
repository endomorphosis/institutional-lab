import TreasuryAdmission
open TreasuryAdmission

-- Here 5 is credited, 4 fills deficits, and 1 is outside the protected meal buffer.
example : totalCredits [(0, 3), (2, 2)] = 5 ∧
    openingNeed 3 [(0, 3), (2, 2)] = 4 ∧ creditedNeed 3 [(0, 3), (2, 2)] = 0 := by decide
example : slack 10 6 4 = 0 ∧ slack 10 6 0 = 4 ∧ slack 5 6 0 = -1 := by decide
-- Equality at each endpoint: zero external slack can flip, debit-sized slack cannot.
example : (0 ≤ slack 6 6 0 ∧ slack 5 6 0 < 0) ∧ ¬(0 ≤ slack 7 6 0 ∧ slack 6 6 0 < 0) := by decide
-- Already-funded movers can change both rosters without changing either public deficit.
example : residentNeed 3 ([1, 4] ++ [5]) = 2 ∧
    residentNeed 3 ([0] ++ [4]) = 3 := by decide
-- Without the funded-mover condition, removing a deficient resident changes need.
example : residentNeed 3 ([4] ++ [0]) = 3 ∧ residentNeed 3 [4] = 0 := by decide
