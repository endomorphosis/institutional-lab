import LeaderSpellHorizon

open LeaderSpellHorizon

example : ∃ d, 11 < d ∧ d ≤ 12 := (event_completion_iff 11 12).2 (by decide)
example : ¬ ∃ d, 12 < d ∧ d ≤ 12 := by
  intro h
  exact (Nat.lt_irrefl 12) ((event_completion_iff 12 12).1 h)
