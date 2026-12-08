import SmartcardDay14Coverage

open SmartcardDay14Coverage

example : paid 15 15 = .notTimely ∧ unpaid 15 = .notTimely := by decide
example : unpaid 13 = .unknown ∧ paid 13 14 = .unknown := by decide
example : ∀ count : Nat, (∃ extra, extra ≤ 5 ∧ count = 1 + extra) ↔
    1 ≤ count ∧ count ≤ 6 := sharp_completion_counts 1 5
