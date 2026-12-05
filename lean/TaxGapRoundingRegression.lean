import TaxGapRounding

-- Estate witness coordinates and constraints in twentieths of a billion.
example : max (70 : Int) (90 - 9) = 81 ∧ min (9 : Int) (110 - 81) = 9 := by decide
example : min (90 : Int) (110 - 7) = 90 ∧ max (7 : Int) (90 - 90) = 7 := by decide
example : (4 : Int) * 90 < 5 * 81 := by decide
-- Employment upper < aggregate lower < aggregate upper < individual lower.
example : (17 : Int) * 1392 < 179 * 254 ∧ 181 * 343 < 45 * 1392 := by decide
