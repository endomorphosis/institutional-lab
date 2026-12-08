import NhsFeedbackDelay

-- The two-action finite example, in units of 1/9666.
example : (8055 : Int) < 9164 ↔ (8055 : Int) < 8055 ∨ (8055 : Int) < 9164 :=
  NhsFeedbackDelay.strict_immediate_gain_partitions 8055 8055 9164 (by decide) (by decide)

example : ¬ ((0 : Int) < 0 ∨ (0 : Int) < 0) := by decide
