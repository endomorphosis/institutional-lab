import Std.Tactic

namespace CounselPossession

/-- Difference of assignment-arm contrasts equals the contrast of
    within-arm endpoint gaps. This does not imply paired individual outcomes. -/
theorem contrast_gap (jt jc at_ ac : Int) :
    (jt - jc) - (at_ - ac) = (jt - at_) - (jc - ac) := by omega

/-- Units are half a display percentage point. At most one unit error
    per input implies at most four units for a four-rate contrast. -/
theorem display_gap_bound (jt jc at_ ac jtr jcr atr acr : Int)
    (hjt : jt - 1 ≤ jtr ∧ jtr ≤ jt + 1)
    (hjc : jc - 1 ≤ jcr ∧ jcr ≤ jc + 1)
    (hat : at_ - 1 ≤ atr ∧ atr ≤ at_ + 1)
    (hac : ac - 1 ≤ acr ∧ acr ≤ ac + 1) :
    ((jt - jc) - (at_ - ac)) - 4 ≤ ((jtr - jcr) - (atr - acr)) ∧
    ((jtr - jcr) - (atr - acr)) ≤ ((jt - jc) - (at_ - ac)) + 4 := by
  omega

theorem strict_negative_guard (displayed possible : Int)
    (h : possible ≤ displayed + 4) (m : displayed < -4) : possible < 0 := by omega

theorem touching_zero_does_not_certify_strict (displayed : Int)
    (h : displayed = -4) : displayed - 4 ≤ 0 ∧ (0 : Int) ≤ displayed + 4 := by omega

end CounselPossession
