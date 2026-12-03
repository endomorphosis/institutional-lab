import HouseholdDayEnvelope

open HouseholdDayEnvelope

-- 2024 whole-day response, three bin masses in half-percentage-point units.
-- The low witness puts 70.5%, 13%, 16.5% at the lower endpoints;
-- the high witness puts 69.5%, 13%, 17.5% at the upper endpoints.
example : score 141 26 33 1 8 15 = 844 := by decide
example : score 139 26 35 7 14 30 = 2387 := by decide

example (x y z : Int)
    (h : x + y + z = 200) (hx : 139 ≤ x ∧ x ≤ 141)
    (hz : 33 ≤ z ∧ z ≤ 35)
    (ha : 1 ≤ a ∧ a ≤ 7) (hb : 8 ≤ b ∧ b ≤ 14) (hc : 15 ≤ c ∧ c ≤ 30) :
    844 ≤ score x y z a b c ∧ score x y z a b c ≤ 2387 := by
  have lo := cumulative_order 141 26 33 x y z 1 8 15
    (by omega) hx.2 (by omega) (by decide) (by decide)
  have hi := cumulative_order x y z 139 26 35 7 14 30
    (by omega) hx.1 (by omega) (by decide) (by decide)
  have mid := day_totals x y z a b c (by omega) (by omega) (by omega) ha hb hc
  have a₀ : score 141 26 33 1 8 15 = 844 := by decide
  have b₀ : score 139 26 35 7 14 30 = 2387 := by decide
  omega
