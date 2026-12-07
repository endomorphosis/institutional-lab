import Lean

namespace ShedLiquidity

theorem band_bounds (hi mid resolved : Int) (h0 : 0 ≤ resolved) (hm : resolved ≤ mid) :
    hi ≤ hi + resolved ∧ hi + resolved ≤ hi + mid := by omega

theorem band_lower_attained (hi mid : Int) (hm : 0 ≤ mid) :
    ∃ resolved : Int, 0 ≤ resolved ∧ resolved ≤ mid ∧ hi + resolved = hi := by
  exact ⟨0, by omega, by omega, by omega⟩

theorem band_upper_attained (hi mid : Int) (hm : 0 ≤ mid) :
    ∃ resolved : Int, 0 ≤ resolved ∧ resolved ≤ mid ∧ hi + resolved = hi + mid := by
  exact ⟨mid, by omega, by omega, by omega⟩

theorem routed_joint_identity (neither priorOnly wouldOnly both : Int) :
    (wouldOnly + both) + (priorOnly + both) -
      (neither + priorOnly + wouldOnly + both) = both - neither := by omega

theorem routed_weight_partition (routed outside n : Int) (h : routed + outside = n) :
    routed = n - outside := by omega

theorem survey_overlap_above_independence :
    (3982909 : Int) * 35977170 > (4191022 + 3982909) * (3825634 + 3982909) := by decide

end ShedLiquidity
