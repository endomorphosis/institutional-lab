import AuditLinkageStress

open AuditLinkageStress

example : prefixMass 2 [9, 8, 1] = 17 := rfl
example : prefixMass 5 [9, 8, 1] = 18 := rfl
example : Pick 2 [9, 8, 1] 17 := prefix_attainable _ _
example {v} (h : Pick 2 [9, 8, 1] v) : v ≤ 17 :=
  top_k_sharp h (by decide)
