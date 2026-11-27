import AuditWorkloadBudget

open AuditWorkloadBudget

example : totalCost 5 [2, 3, 7] = 27 := by decide
example : totalCost 0 [] = 0 := by decide
