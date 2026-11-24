import DualAuditSignals

open DualAuditSignals

example : differential eitherRule (pinned 1 6) < 5 ∧ 5 < differential eitherRule (pinned 1 2) := by
  decide
example : best (pinned 1 6) = 6 ∧ best (pinned 1 2) = 8 := by decide
example : differential firstRule (pinned 1 6) = 6 ∧ differential firstRule (pinned 1 2) = 6 := by
  decide
example : differential eitherRule (pinned 5 24) = 26 ∧ best (pinned 5 24) = 30 := by decide
