import RiskSetTilt

/-- Noncrossing tilts can consume the gain from a correct direction. -/
example : ¬ (-120*(1 : Int) + 136*0 + 8*15 < 0) := by
  rw [RiskSetTilt.pooled_break_even]
  decide
