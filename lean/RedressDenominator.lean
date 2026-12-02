import Std

/-! Exact integer accounting in common scaled currency units. Neither the
cash records nor the tolerance of their published percentages is formalized. -/
namespace RedressDenominator

theorem gap_decomposition (allocated sent claimed : Int) :
    allocated - claimed = (allocated - sent) + (sent - claimed) := by
  omega

theorem claim_gap_bounds (allocated sent lo hi claimed : Int)
    (hl : lo ≤ claimed) (hu : claimed ≤ hi) :
    (allocated - sent) + (sent - hi) ≤ allocated - claimed ∧
      allocated - claimed ≤ (allocated - sent) + (sent - lo) := by
  omega

/-- Upper/lower amount bounds suffice to order shares with positive denominators.
    Ratios are compared by cross multiplication. -/
theorem strict_share_order (c1 c2 u1 l2 a1 a2 : Int)
    (h1 : c1 ≤ u1) (h2 : l2 ≤ c2) (ha1 : 0 ≤ a1) (ha2 : 0 ≤ a2)
    (separated : u1 * a2 < l2 * a1) :
    c1 * a2 < c2 * a1 := by
  have h3 := Int.mul_le_mul_of_nonneg_right h1 ha2
  have h4 := Int.mul_le_mul_of_nonneg_right h2 ha1
  omega

end RedressDenominator
