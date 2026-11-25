import AuditActionSubstitution

open AuditActionSubstitution

example : visible 1 0 0 > quiet 1 0 0 ∧ quiet 1 0 0 > 0 := by decide
example : visible 1 0 1 < 0 ∧ quiet 1 0 0 > 0 := by decide
example : visible 20 0 11 < 0 ∧ quiet 20 0 13 < 0 ∧ falseMass 0 11 13 = 24 := by
  decide
