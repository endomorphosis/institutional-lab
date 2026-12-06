import ArchigosClockAttribution

open ArchigosClockAttribution

example : durationTwice 10 5 11 7 = 9 ∧ mixTwice 10 5 11 7 = -3 := by
  unfold durationTwice mixTwice
  decide
example : ¬ (mixTwice 10 5 5 7 < durationTwice 10 5 5 7) := by
  rw [duration_larger_iff]
  decide
