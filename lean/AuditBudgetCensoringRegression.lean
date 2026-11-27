import AuditBudgetCensoring

open AuditBudgetCensoring

-- If even the last position fits, the order cannot change this pair's coverage.
example : included 10 5 + included 10 8 = included 10 3 + included 10 8 := by
  decide

-- Positive work between the two positions is included in both late totals.
example : included 7 8 + included 7 13 < included 7 3 + included 7 13 := by
  decide
