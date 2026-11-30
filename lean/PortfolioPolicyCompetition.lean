import Std

namespace PortfolioPolicyCompetition

-- Amounts and shares are written in common integer scales.
def margin (home rival localDelta rivalDelta privateDelta : Int) : Int :=
  home * localDelta + rival * rivalDelta + privateDelta

theorem allocation_conserves (scale home rival passive receipt : Int)
    (shares : home + rival + passive = scale) :
    home * receipt + rival * receipt + passive * receipt = scale * receipt := by
  rw [← Int.add_mul, ← Int.add_mul, shares]

theorem cross_claim_threshold (home rival loss rivalGain privateGain : Int) :
    0 < margin home rival (-loss) rivalGain privateGain ↔
      home * loss < rival * rivalGain + privateGain := by
  simp only [margin, Int.mul_neg]
  omega

theorem larger_rival_claim_raises_margin (home a b localDelta rivalDelta privateDelta : Int)
    (shareOrder : a ≤ b) (rivalGains : 0 ≤ rivalDelta) :
    margin home a localDelta rivalDelta privateDelta ≤
      margin home b localDelta rivalDelta privateDelta := by
  have h := Int.mul_le_mul_of_nonneg_right shareOrder rivalGains
  unfold margin
  omega

theorem larger_rival_claim_lowers_margin (home a b localDelta rivalDelta privateDelta : Int)
    (shareOrder : a ≤ b) (rivalLoses : rivalDelta ≤ 0) :
    margin home b localDelta rivalDelta privateDelta ≤
      margin home a localDelta rivalDelta privateDelta := by
  have hz : 0 ≤ -rivalDelta := by omega
  have h := Int.mul_le_mul_of_nonneg_right shareOrder hz
  simp only [Int.mul_neg] at h
  unfold margin
  omega

end PortfolioPolicyCompetition
