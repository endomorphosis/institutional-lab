import Std

namespace BenefitLedgerMinimum

/-- All minimum balances in [0,b] fit the same synthetic monthly totals.
    The first day closes at m, the second at 2*b-m, and later days at b. -/
theorem fixed_summary_witness (b m extra : Int)
    (hm : 0 ≤ m) (hb : m ≤ b) :
    let p := b - m
    let close1 := b - p
    let close2 := close1 + 2*b - 2*m
    let close3 := close2 - p
    0 ≤ p ∧ 0 ≤ 2*m ∧ p + 2*m + p = 2*b ∧
    close1 = m ∧ m ≤ close2 ∧ close3 = b ∧ m ≤ b ∧
    close1 + close2 + close3 + extra*b = (3+extra)*b := by
  dsimp
  rw [Int.add_mul]
  omega

/-- Two adjacent whole-dollar ledgers telescope without ignoring residuals. -/
theorem preserve_bridge_residual (opening middle closing d1 d2 p1 p2 r1 r2 : Int)
    (h1 : middle = opening + d1 - p1 + r1)
    (h2 : closing = middle + d2 - p2 + r2) :
    closing - opening = (d1+d2) - (p1+p2) + (r1+r2) := by omega

end BenefitLedgerMinimum
