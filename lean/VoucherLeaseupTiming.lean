import Std

namespace VoucherLeaseupTiming

def absCount (x : Int) : Int := max x (-x)

/-- With the first two bins losing mass and the last two gaining mass,
    twice TV equals twice the drop in cumulative mass at the boundary. -/
theorem twice_tv_at_boundary (a b c d : Int)
    (h : a + b + c + d = 0) (ha : a ≤ 0) (hb : b ≤ 0)
    (hc : 0 ≤ c) (hd : 0 ≤ d) :
    absCount a + absCount b + absCount c + absCount d = -2 * (a + b) := by
  unfold absCount
  simp only [Int.max_def]
  split <;> split <;> split <;> split <;> omega

/-- A fixed shape fails when the normalized early share differs:
    a cohort-size rescaling has equal cross products. -/
theorem fixed_shape_excluded (early annual earlyLater annualLater : Nat)
    (gap : earlyLater * annual < early * annualLater) :
    earlyLater * annual ≠ early * annualLater := by
  omega

/-- Day 90 mismatch survives the closed half-unit bands of Exhibit 5.
    Inputs are counts on a hypothetical grid of 2,000 search events. -/
theorem day90_bands_exclude_same_shape (early annual earlyLater annualLater : Nat)
    (he : 931 ≤ early) (ha : annual ≤ 1315)
    (hel : earlyLater ≤ 653) (hal : 1145 ≤ annualLater) :
    earlyLater * annual < early * annualLater := by
  have lower : 931 * 1145 ≤ early * annualLater := Nat.mul_le_mul he hal
  have upper : earlyLater * annual ≤ 653 * 1315 := Nat.mul_le_mul hel ha
  omega

/-- The forward forecast residual and inverse annual inference error
    have opposite signs after clearing their distinct denominators. -/
theorem residual_sign_dual (early annual earlyLater annualLater : Int) :
    0 < early * annualLater - earlyLater * annual ↔
     earlyLater * annual - early * annualLater < 0 := by
  omega

end VoucherLeaseupTiming
