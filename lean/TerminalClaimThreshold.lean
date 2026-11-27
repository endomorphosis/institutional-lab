import Std

namespace TerminalClaimThreshold

/-- Amounts are represented in a shared positive integer scale. The terminal
    loss is already discounted and signed (restraint value minus request value). -/
def requestGain (datedCashGain discountedTerminalLoss : Int) : Int :=
  datedCashGain - discountedTerminalLoss

theorem strict_restraint_iff (cash loss : Int) :
    requestGain cash loss < 0 ↔ cash < loss := by
  unfold requestGain
  omega

/-- The endpoint tests are sharp because the uncertainty interval is closed. -/
theorem restraint_for_all_iff (cash lo hi : Int) (h : lo ≤ hi) :
    (∀ loss, lo ≤ loss → loss ≤ hi → requestGain cash loss < 0) ↔ cash < lo := by
  constructor
  · intro ha
    exact (strict_restraint_iff cash lo).mp (ha lo (Int.le_refl lo) h)
  · intro ha loss hl _
    apply (strict_restraint_iff cash loss).mpr
    omega

theorem request_for_all_iff (cash lo hi : Int) (h : lo ≤ hi) :
    (∀ loss, lo ≤ loss → loss ≤ hi → 0 < requestGain cash loss) ↔ hi < cash := by
  unfold requestGain
  constructor
  · intro ha
    have he := ha hi h (Int.le_refl hi)
    omega
  · intro ha loss _ hh
    omega

theorem selective_reversal_iff (auditedCash otherCash loss : Int) :
    (requestGain auditedCash loss < 0 ∧ 0 < requestGain otherCash loss) ↔
      auditedCash < loss ∧ loss < otherCash := by
  unfold requestGain
  omega

end TerminalClaimThreshold
