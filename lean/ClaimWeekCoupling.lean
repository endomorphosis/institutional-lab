import Std

namespace ClaimWeekCoupling

/-- The positive excess above a shared cap has increasing differences:
    aligning two ordered pairs cannot lower their total excess. -/
theorem aligned_swap (aLow aHigh bLow bHigh cap : Nat)
    (ha : aLow ≤ aHigh) (hb : bLow ≤ bHigh) :
    (aLow+bHigh-cap) + (aHigh+bLow-cap) ≤
      (aLow+bLow-cap) + (aHigh+bHigh-cap) := by
  omega

/-- The amount served and the amount above the cap exactly partition claims. -/
theorem excess_partition (claims cap : Nat) :
    min claims cap + (claims-cap) = claims := by
  simp only [Nat.min_def]
  split <;> omega

end ClaimWeekCoupling
