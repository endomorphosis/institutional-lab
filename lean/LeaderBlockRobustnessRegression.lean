import LeaderBlockRobustness

open AuditLinkageStress LeaderBlockRobustness

example {v} (p : Pick 1 [9, 4, 1] v) : 0 < (10 : Int) - (v : Int) :=
  positive_after_any_budgeted_loss (by decide) (by decide) p

example : ∃ v, Pick 2 [9, 4, 1] v ∧ (10 : Int) - (v : Int) ≤ 0 :=
  nonpositive_witness (by decide)
