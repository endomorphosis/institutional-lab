import VerificationCoverage

open VerificationCoverage

example : falling 5 3 = 60 ∧ falling 2 3 = 0 := by decide
example : falling 3 2 * falling 5 1 < falling 3 1 * falling 5 2 := by decide
example : 2376 * 3200 < 2376 * 3935 := by decide
