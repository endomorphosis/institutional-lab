import AppealFixedHorizon
open AppealFixedHorizon

private def sample : List Appeal :=
  [⟨some (30, .partialRemand)⟩, ⟨some (31, .full)⟩,
   ⟨some (30, .unclassified)⟩, ⟨none⟩]

example : count 30 allClosed sample = 2 := by decide
example : count 30 reversal sample = 1 := by decide
example : count 31 reversal sample = 2 := by decide
example : count 30 reversal sample ≤ count 31 reversal sample :=
  cumulative_reversal 30 31 sample (by decide)
example : count 30 reversal sample ≤ count 30 allClosed sample :=
  reversal_le_closed 30 sample
