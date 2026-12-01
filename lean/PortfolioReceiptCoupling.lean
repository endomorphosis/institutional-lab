import Std

namespace PortfolioReceiptCoupling

/-- The two binary marginals have equal halves, each of unnormalized mass m.
The high-high and low-low cells each have mass q. Stakes use a scale of four. -/
def moment4 (m q : Int) : Int := (m - q) * 1 + q * 7

/-- One half of the local one-unit loss plus the rival receipt increment.
Multiply the expected margin by eight times the total mass (2*m). -/
def margin8AgainstR (m q : Int) : Int := -8 * m + 2 * moment4 m q

theorem receipt_moment_shift (m q₁ q₂ : Int) :
    moment4 m q₂ - moment4 m q₁ = 6 * (q₂ - q₁) := by
  unfold moment4
  omega

theorem extraction_margin (m q : Int) :
    margin8AgainstR m q = 12 * q - 6 * m := by
  unfold margin8AgainstR moment4
  omega

theorem restraint_is_strict_reply_iff (m q : Int) :
    margin8AgainstR m q < 0 ↔ 2 * q < m := by
  rw [extraction_margin]
  omega

theorem extraction_is_strict_reply_iff (m q : Int) :
    0 < margin8AgainstR m q ↔ m < 2 * q := by
  rw [extraction_margin]
  omega

theorem sharp_margin_range (m q : Int) (hlo : 0 ≤ q) (hhi : q ≤ m) :
    margin8AgainstR m 0 ≤ margin8AgainstR m q ∧
      margin8AgainstR m q ≤ margin8AgainstR m m := by
  simp only [extraction_margin]
  omega

/-- Against extraction the stand-alone difference uses the receiving value's
marginal mean, and the rival increment is a fixed four times the stake.
Here both means are unchanged by the coupling and the net is exactly zero. -/
theorem against_X_zero (m q : Int) :
    (m-q)*2 + q*2 + q*(-4) + (m-q)*(-4) + 2*(q + (m-q)) = 0 := by
  omega

end PortfolioReceiptCoupling
