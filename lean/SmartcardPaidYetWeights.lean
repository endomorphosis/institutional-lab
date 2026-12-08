import Std.Tactic

namespace SmartcardPaidYetWeights

/-- Count masses and officially weighted masses are distinct.
The positive weights are expressed in units of their lower bound. -/
theorem equal_weights_identify_count_center (p u wp wu : Int)
    (hp : wp = p) (hu : wu = u) (center : wp = 9*wu) :
    10*p = 9*(p+u) := by omega

theorem ratio_three_central_count_bounds (p u wp wu : Int)
    (hp : p ≤ wp ∧ wp ≤ 3*p) (hu : u ≤ wu ∧ wu ≤ 3*u)
    (center : wp = 9*wu) :
    3*(p+u) ≤ 4*p ∧ 28*p ≤ 27*(p+u) := by omega

theorem ratio_nine_central_count_bounds (p u wp wu : Int)
    (hp : p ≤ wp ∧ wp ≤ 9*p) (hu : u ≤ wu ∧ wu ≤ 9*u)
    (center : wp = 9*wu) :
    p + u ≤ 2*p ∧ 82*p ≤ 81*(p+u) := by omega

theorem ratio_three_display_envelope (p u wp wu : Int)
    (hp : p ≤ wp ∧ wp ≤ 3*p) (hu : u ≤ wu ∧ wu ≤ 3*u)
    (rounded : 17*(wp+wu) ≤ 20*wp ∧ 20*wp ≤ 19*(wp+wu)) :
    17*(p+u) ≤ 26*p ∧ 58*p ≤ 57*(p+u) := by omega

theorem ratio_nine_display_envelope (p u wp wu : Int)
    (hp : p ≤ wp ∧ wp ≤ 9*p) (hu : u ≤ wu ∧ wu ≤ 9*u)
    (rounded : 17*(wp+wu) ≤ 20*wp ∧ 20*wp ≤ 19*(wp+wu)) :
    17*(p+u) ≤ 44*p ∧ 172*p ≤ 171*(p+u) := by omega

theorem ratio_nine_low_count_witness :
    10 * (1*9 : Int) = 9 * (1*9 + 1*1) ∧ 2 * (1 : Int) = 1+1 := by decide

theorem ratio_nine_high_count_witness :
    10 * (81*1 : Int) = 9 * (81*1 + 1*9) ∧ 82 * (81 : Int) = 81*(81+1) := by decide

end SmartcardPaidYetWeights
