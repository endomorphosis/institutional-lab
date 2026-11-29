import AuditMissingPairs

open AuditMissingPairs

example : (-200 : Int) ≤ -10 ∧ (-10 : Int) ≤ 200 := by
  have h := bounded_completion 0 200 (-10) (by decide) (by decide)
  omega

example : (-100 : Int) ≤ 30 ∧ (70 : Int) ≤ 100 :=
  linked_interval_nested 0 50 80 20 (by decide) (by decide)

example : (∃ a : Int, -5 ≤ a ∧ a ≤ 5 ∧ 2 + a = 2 - 5) ∧
    (∃ a : Int, -5 ≤ a ∧ a ≤ 5 ∧ 2 + a = 2 + 5) :=
  both_endpoints_attained 2 5 (by decide)
