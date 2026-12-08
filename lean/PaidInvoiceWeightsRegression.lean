import PaidInvoiceWeights

open PaidInvoiceWeights

example : (2 : Int) * (18 + 1) < 18 * (2 + 3) :=
  (value_exceeds_count_iff 2 3 18 1).2 (by decide)

example : ¬ (4 : Int) * (4 + 5) < 4 * (4 + 5) := by decide

example : (632 : Int) * 1759 < 833 * 2250 ∧
    (20494 : Int) * 30258 < 24196 * 28059 := sherwood_nhs_year_direction_differs
