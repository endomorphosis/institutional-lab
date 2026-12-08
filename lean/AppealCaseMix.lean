import Lean

namespace AppealCaseMix

/-- Corners are shares with any common positive denominator cleared. -/
theorem first_mix_then_within (base mixCorner final : Int) :
    (mixCorner-base)+(final-mixCorner) = final-base := by omega

theorem first_within_then_mix (base withinCorner final : Int) :
    (withinCorner-base)+(final-withinCorner) = final-base := by omega

theorem symmetric_corner_identity (old oldRates newRates new : Int) :
    ((oldRates-old)+(new-newRates)) + ((newRates-old)+(new-oldRates))
      = 2*(new-old) := by omega

theorem within_can_offset_mix (mix within change : Int)
    (id : change=mix+within) (mneg : mix<0) (rise : 0<change) :
    0 < within ∧ change < within := by omega

theorem higher_count_lower_rate_control :
    (493 : Nat) < 714 ∧ (714 : Nat)*4182 < 493*9048 := by decide

end AppealCaseMix
