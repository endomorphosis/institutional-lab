import EligibilitySelection

open EligibilitySelection

-- Pooled means 50/100 and 60/100, high-stratum weights 25% and 75%.
-- n = 20 and score cap = 5; the common denominator is 15 * 5 * 100.
example : lower 60 25 = 35 ∧ upper 60 75 = 60 := by decide
example : Feasible 60 75 25 35 ∧ Feasible 60 75 25 60 := by simp [Feasible]
example : contrast 20 5 15 50 60 35 = 2750 := by decide
example : contrast 20 5 15 50 60 60 = -2250 := by decide
example : contrast 20 15 15 50 60 35 = 750 := by decide
