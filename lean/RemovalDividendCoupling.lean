import Std

namespace RemovalDividendCoupling

-- Marginal and cell masses are in a common integer scale with total n.
def JointLaw (n p q x : Int) : Prop :=
  0 ≤ x ∧ 0 ≤ p - x ∧ 0 ≤ q - x ∧ 0 ≤ n - p - q + x

theorem joint_law_iff_bounds (n p q x : Int) :
    JointLaw n p q x ↔ max 0 (p + q - n) ≤ x ∧ x ≤ min p q := by
  unfold JointLaw
  omega

theorem endpoints_attainable (n p q : Int)
    (hp : 0 ≤ p ∧ p ≤ n) (hq : 0 ≤ q ∧ q ≤ n) :
    JointLaw n p q (max 0 (p + q - n)) ∧ JointLaw n p q (min p q) := by
  rw [joint_law_iff_bounds, joint_law_iff_bounds]
  omega

-- The payoff contrast is written with the same denominator as the masses.
-- A premium only on the high-dividend replacement cell is nonnegative.
def gap (base premium x : Int) : Int := base + premium * x

theorem endpoint_gap_bounds (n p q x base premium : Int)
    (law : JointLaw n p q x) (nonneg : 0 ≤ premium) :
    gap base premium (max 0 (p + q - n)) ≤ gap base premium x ∧
      gap base premium x ≤ gap base premium (min p q) := by
  obtain ⟨lo, hi⟩ := (joint_law_iff_bounds n p q x).mp law
  exact ⟨Int.add_le_add_left (Int.mul_le_mul_of_nonneg_left lo nonneg) _,
    Int.add_le_add_left (Int.mul_le_mul_of_nonneg_left hi nonneg) _⟩

-- Full retention in the fixture: the unconditioned payoff gap uses stay
-- payoff 10, replacement payoffs 4 and 16, gain 3, and restraint payoff 12.
theorem full_retention_payoff (n p x : Int) :
    3 * n + 10 * (n - p) + 4 * (p - x) + 16 * x - 12 * n =
      gap (n - 6 * p) 12 x := by
  unfold gap
  omega

end RemovalDividendCoupling
