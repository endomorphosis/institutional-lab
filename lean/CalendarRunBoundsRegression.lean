import CalendarRunBounds
open CalendarRunBounds

-- For a thirty-day calendar, twenty days can avoid a three-day run.
example : ∃ xs : List Nat, xs.length = 10 + 1 ∧ totalDays xs = 20 ∧ capped 2 xs :=
  (calendar_run_cap_iff 20 10 2).2 (by decide)

-- Twenty-one days cannot avoid a three-day run; twenty-four can avoid five.
example : ¬∃ xs : List Nat, xs.length = 9 + 1 ∧ totalDays xs = 21 ∧ capped 2 xs := by
  rw [calendar_run_cap_iff]
  decide

example : ∃ xs : List Nat, xs.length = 6 + 1 ∧ totalDays xs = 24 ∧ capped 4 xs :=
  (calendar_run_cap_iff 24 6 4).2 (by decide)

example : ¬∃ xs : List Nat, xs.length = 5 + 1 ∧ totalDays xs = 25 ∧ capped 4 xs := by
  rw [calendar_run_cap_iff]
  decide
