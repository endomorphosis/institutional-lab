import CommonsOathClock
open CommonsOathClock

example : first.writMotion - first.vacancy = 2 := by decide
example : second.writMotion - second.vacancy = 0 := by decide
example : Selected first 38 ∧ ¬ Chamber first 38 := by decide
example : Selected first 83 ∧ ¬ Chamber first 83 := by decide
example : Selected first 84 ∧ Chamber first 84 := by decide
example : ¬ Selected second 37 := by decide
example : AgreeAfterPoll second [84, 85] := by
  apply (sitting_agreement _ _).mpr
  intro d listed _
  simp [second] at listed ⊢
  omega
