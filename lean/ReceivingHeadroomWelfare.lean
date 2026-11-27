import Std

namespace ReceivingHeadroomWelfare

def overflow (incoming headroom : Int) : Int :=
  if headroom < incoming then incoming-headroom else 0

/-- Excess load with a pooled service buffer cannot exceed the sum of
separate burdens, absent resource-sharing frictions. -/
theorem pooled_overflow_le (a b x y : Int) :
    overflow (a+b) (x+y) ≤ overflow a x + overflow b y := by
  unfold overflow
  split <;> split <;> split <;> omega

/-- Twice the change in expected overload under the two equal-weight
worlds. Hold both admission loads fixed and move only service headroom. -/
def twiceExtra (b c : Int) : Int :=
  overflow 200 b + overflow 200 c - (overflow 50 b + overflow 50 c)

theorem fixed_headroom_envelope (b c : Int)
    (hb : 0 ≤ b) (hc : 0 ≤ c) (total : b+c = 300) :
    100 ≤ twiceExtra b c ∧ twiceExtra b c ≤ 150 := by
  unfold twiceExtra overflow
  split <;> split <;> split <;> split <;> omega

theorem balanced_attains_lower : twiceExtra 150 150 = 100 := by decide
theorem uneven_attains_upper : twiceExtra 50 250 = 150 := by decide

/-- With 500 units of burden, saving 30,000 requires twice the
incremental overload to be strictly below 120. -/
theorem helps_at_500_iff_split (b c : Int)
    (hb : 0 ≤ b) (hc : 0 ≤ c) (total : b+c = 300) :
    twiceExtra b c < 120 ↔ 80 < b ∧ b < 220 := by
  unfold twiceExtra overflow
  split <;> split <;> split <;> split <;> omega

/-- Favor the swap on summed resident welfare exactly when the excess
receiving burden is smaller than the origin loss it avoids. -/
theorem swap_advantage (originGain addedOverload unitLoss : Int) :
    0 < originGain - addedOverload*unitLoss ↔ addedOverload*unitLoss < originGain := by
  omega

end ReceivingHeadroomWelfare
