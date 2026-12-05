import SplitBenefitSchedule

open SplitBenefitSchedule

-- A normalized two-unit payment with a one-unit advance, on date indices.
example :
    splitBy 2 23 1 2 1 = 0 ∧ splitBy 2 23 1 2 2 = 1 ∧
    splitBy 2 23 1 2 22 = 1 ∧ splitBy 2 23 1 2 23 = 2 := by decide

example : regularBy 23 2 22 = 0 ∧ regularBy 23 2 23 = 2 := by decide
