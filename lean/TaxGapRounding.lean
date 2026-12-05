import Lean

namespace TaxGapRounding

-- x is late cash and y is residual gap, scaled to integers.
-- Their sum is gross gap; n and l record the marginal display envelopes.
theorem dominating_corners (x y glo ghi llo lhi nlo nhi : Int)
    (g : glo ≤ x + y ∧ x + y ≤ ghi)
    (l : llo ≤ x ∧ x ≤ lhi) (n : nlo ≤ y ∧ y ≤ nhi) :
    let xl := max llo (glo - nhi)
    let xh := min lhi (ghi - nlo)
    xl ≤ x ∧ y ≤ min nhi (ghi - xl) ∧
      x ≤ xh ∧ max nlo (glo - xh) ≤ y := by
  dsimp
  omega

-- Positive gross denominators allow this cross-multiplication comparison.
theorem ratio_order (x y u v : Int) (hx : 0 ≤ x) (hv : 0 ≤ v)
    (hl : x ≤ u) (hn : v ≤ y) : x * (u + v) ≤ u * (x + y) := by
  have a := Int.mul_le_mul_of_nonneg_left hn hx
  have b := Int.mul_le_mul_of_nonneg_right hl (show 0 ≤ y by omega)
  simp only [Int.mul_add]
  rw [Int.mul_comm u x]
  omega

end TaxGapRounding
