import AuditQuotaPreflight

open AuditLinkageStress AuditQuotaPreflight

example (c) (h : Pick 2 [9, 8, 3] c) : c ≤ 17 :=
  every_quota_subset_fits (by decide) (by decide) h

example : ∃ c, Pick 2 [9, 8, 3] c ∧ 16 < c :=
  insufficient_cap_has_witness (by decide)
