import OregonSmallClaimsClock
open OregonSmallClaimsClock

-- Epoch January 1; service January 6.
example : withinDays 0 (-1) 5 5 ∧ withinDays 0 (-1) 5 19 ∧
    ¬ withinDays 0 (-1) 5 20 := by
  unfold withinDays elapsed duration
  decide

example : withinDays 0 0 5 20 ∧ withinDays 0 0 5 35 ∧
    ¬ withinDays 0 0 5 36 := by
  unfold withinDays elapsed duration
  decide

example : ¬ withinDays 0 0 5 4 ∧ ¬ withinDays 0 7 5 5 := by
  unfold withinDays elapsed duration
  decide
