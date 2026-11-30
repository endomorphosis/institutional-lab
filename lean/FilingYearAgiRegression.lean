import FilingYearAgi
open FilingYearAgi

-- Drift exactly to zero is not a strict reversal.
example : ¬ ((5 : Int) - 5 < 0) := by decide
example : (3 : Int) - 5 < 0 := (strict_negative_flip_iff 6 5 3 5 (by decide)).2 (by decide)
example : 0 < (7 : Int) - 5 := (strict_positive_flip_iff 2 5 7 5 (by decide)).2 (by decide)
