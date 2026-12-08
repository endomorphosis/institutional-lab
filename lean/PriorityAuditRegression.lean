import PriorityAudit

open PriorityAudit

example : forcedTotal 12 = -32 ∧ forcedTotal 17 = 8 := by decide
example : holdTotal 17 = -4 ∧ holdTotal 18 = 4 := by decide
example : forcedTotal 16 = 0 := by decide
