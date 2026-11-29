import Std

namespace QueueFactorial

/-- Change in the order contrast when opening executive status is used. -/
def interaction (liveBase liveReverse openingBase openingReverse : Int) : Int :=
  (openingReverse - openingBase) - (liveReverse - liveBase)

theorem interaction_also_policy_difference
    (liveBase liveReverse openingBase openingReverse : Int) :
    interaction liveBase liveReverse openingBase openingReverse =
      (openingReverse - liveReverse) - (openingBase - liveBase) := by
  unfold interaction
  omega

/-- Because each arm pair shares a cohort, common crossers cancel separately. -/
theorem interaction_from_discordances
    (liveBoth liveOnlyBase liveOnlyReverse openingBoth openingOnlyBase openingOnlyReverse : Int) :
    interaction (liveBoth + liveOnlyBase) (liveBoth + liveOnlyReverse)
      (openingBoth + openingOnlyBase) (openingBoth + openingOnlyReverse) =
      (openingOnlyReverse - openingOnlyBase) - (liveOnlyReverse - liveOnlyBase) := by
  unfold interaction
  omega

end QueueFactorial
