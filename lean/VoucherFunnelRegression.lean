import VoucherFunnel

open VoucherFunnel

example : 2125 * 1491 < 721 * 15487 :=
  riverside_cannot_close_at_fixed_approval 2125 (by decide)

-- This same result is false if the assumed fixed approval ceiling is removed.
example : 15487 * 1491 ≥ 721 * 15487 := by decide

-- The source reports both downstream rates as 72% when rounded to a whole
-- percentage point, even though the exact ratios differ.
example : 143 * 999 ≤ 200 * 721 ∧ 200 * 721 < 145 * 999 ∧
    143 * 2125 ≤ 200 * 1532 ∧ 200 * 1532 < 145 * 2125 := by decide
example : 721 * 2125 > 1532 * 999 := by decide

-- Neutralize the downstream difference without neutralizing the overall gap.
example : (999 * 18) * (15487 * 25) > (2125 * 18) * (1491 * 25) := by decide
