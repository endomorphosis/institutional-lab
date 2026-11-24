import EligibilityRetention

open EligibilityRetention

example : policy true true true 2 = .idle := by decide
example : policy true true true 3 = .service := by decide
example : policy true true true 4 = .service := by decide
example : policy true true true 6 = .display := by decide
example : policy true false true 6 = .service := by decide
example : policy false false true 6 = .idle := by decide
example : policy false true true 6 = .display := by decide
example : policy true true false 6 = .idle := by decide
