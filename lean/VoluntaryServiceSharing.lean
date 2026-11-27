import Std

namespace VoluntaryServiceSharing

/-- Fixed matched 50/250 split: no tight-state transfer, at most 50 roomy-state units.
    Strict local gains, payment funded only from the recipient's in-state budget. -/
def quantity (price budget : Nat) : Nat :=
  if 100 < price ∧ price < 500 then min 50 (budget / price) else 0

def donorDelta (q : Nat) (price : Int) : Int := (price - 100) * q
def recipientDelta (q : Nat) (price : Int) : Int := (500 - price) * q

/-- Twice the expected combined advantage across the two equiprobable states. -/
def twiceAdvantage (q : Nat) (price : Int) : Int :=
  -15000 + donorDelta q price + recipientDelta q price

theorem payment_cancels (q : Nat) (price : Int) :
    twiceAdvantage q price = -15000 + 400 * (q : Int) := by
  simp only [twiceAdvantage, donorDelta, recipientDelta]
  rw [Int.add_assoc, ← Int.add_mul]
  congr 1
  omega

theorem strict_gain_iff (q : Nat) (price : Int) :
    0 < twiceAdvantage q price ↔ 38 ≤ q := by
  rw [payment_cancels]
  omega

theorem zero_offer (budget : Nat) : quantity 0 budget = 0 := rfl

theorem strict_price_floor (price budget : Nat) (h : price ≤ 100) :
    quantity price budget = 0 := by
  simp [quantity, Nat.not_lt.mpr h]

theorem strict_price_ceiling (price budget : Nat) (h : 500 ≤ price) :
    quantity price budget = 0 := by
  simp [quantity, Nat.not_lt.mpr h]

theorem budget_and_price_iff (price budget : Nat) :
    0 < twiceAdvantage (quantity price budget) (price : Int) ↔
      100 < price ∧ price < 500 ∧ 38 * price ≤ budget := by
  rw [strict_gain_iff]
  by_cases h : 100 < price ∧ price < 500
  · have hp : 0 < price := by omega
    simpa [quantity, h, h.1, h.2, Nat.le_min] using
      (Nat.le_div_iff_mul_le (x := 38) (y := budget) hp)
  · simp only [quantity, if_neg h]
    constructor
    · omega
    · exact fun v => (h ⟨v.1, v.2.1⟩).elim

theorem quoted_budget_threshold (budget : Nat) :
    0 < twiceAdvantage (quantity 101 budget) 101 ↔ 3838 ≤ budget := by
  simpa using (budget_and_price_iff 101 budget)

theorem minimum_successful_budget (budget : Nat) :
    (∃ price : Nat, 0 < twiceAdvantage (quantity price budget) (price : Int)) ↔
      3838 ≤ budget := by
  constructor
  · rintro ⟨price, h⟩
    obtain ⟨hp, _, hb⟩ := (budget_and_price_iff price budget).mp h
    exact Nat.le_trans (Nat.mul_le_mul_left 38 hp) hb
  · intro hb
    exact ⟨101, (quoted_budget_threshold budget).mpr hb⟩

theorem quoted_boundary_values :
    twiceAdvantage (quantity 101 3837) 101 = -200 ∧
    twiceAdvantage (quantity 101 3838) 101 = 200 := by decide

end VoluntaryServiceSharing
