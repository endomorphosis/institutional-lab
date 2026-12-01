import Std

namespace SharedCollectionStock

/-- One common scale for a binary pair's margins and joint mass. -/
theorem overlap_iff (mass a b q : Int) :
    (0 ≤ mass - a - b + q ∧ 0 ≤ a - q ∧ 0 ≤ b - q ∧ 0 ≤ q) ↔
      max 0 (a + b - mass) ≤ q ∧ q ≤ min a b := by
  omega

/-- Collecting both claims from the same nonnegative stock incurs a nonnegative
deduction relative to valuing each notice at its isolated realized payment. -/
theorem joint_shortfall_nonneg (stock a b : Int) (hStock : 0 ≤ stock)
    (ha : 0 ≤ a) (hb : 0 ≤ b) :
    0 ≤ min stock a + min stock b - min stock (a + b) := by
  omega

def collected (aOnly bOnly both pA pB q : Int) : Int :=
  (pA - q) * aOnly + (pB - q) * bOnly + q * both

theorem collection_overlap_identity (aOnly bOnly both pA pB q : Int) :
    collected aOnly bOnly both pA pB q =
      pA * aOnly + pB * bOnly - q * (aOnly + bOnly - both) := by
  simp only [collected, Int.sub_mul, Int.mul_sub, Int.mul_add]
  omega

def advantage (base deduction qC qD : Int) : Int :=
  base + deduction * (qD - qC)

/-- No cross-arm matching restriction is required for the bound. -/
theorem upper_advantage (base deduction qC qD cMin dMax : Int)
    (hDeduction : 0 ≤ deduction) (hc : cMin ≤ qC) (hd : qD ≤ dMax) :
    advantage base deduction qC qD ≤ advantage base deduction cMin dMax := by
  unfold advantage
  exact Int.add_le_add_left
    (Int.mul_le_mul_of_nonneg_left (by omega) hDeduction) base

/-- Four equally weighted worlds in the fixture give one possible pair of
upper-endpoint overlaps: zero on compliance and two on diversion. With
both six-unit claims individually payable, the threshold for strict
deterrence for all overlaps follows by checking this sharp endpoint. -/
theorem fixture_worst_strict_iff (stock : Int) :
    advantage (-4) (12 - stock) 0 2 < 0 ↔ 10 < stock := by
  simp only [advantage, Int.sub_zero, Int.sub_mul]
  omega

/-- The same strict threshold with actual caps, including stocks below either
claim demand and stocks above the sum of the demands. -/
theorem fixture_capped_worst_strict_iff (stock : Int) :
    advantage (8 - 2 * min stock 6) (2 * min stock 6 - min stock 12) 0 2 < 0 ↔
      10 < stock := by
  simp only [advantage, Int.sub_zero, Int.sub_mul]
  omega

end SharedCollectionStock
