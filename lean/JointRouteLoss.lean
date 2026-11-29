import Std

/-! Accounting for the mean of both substitution orders. Losses are signed integers
here; the same accounting holds for rational losses after a common-denominator scaling.
The statements concern arithmetic, not causal effects or forecast accuracy. -/

namespace JointRouteLoss

def countTwice (l00 l10 l01 l11 : Int) : Int := (l00 - l10) + (l01 - l11)

def rateTwice (l00 l10 l01 l11 : Int) : Int := (l00 - l01) + (l10 - l11)

theorem loss_allocation_conserves (l00 l10 l01 l11 : Int) :
    countTwice l00 l10 l01 l11 + rateTwice l00 l10 l01 l11 = 2 * (l00 - l11) := by
  unfold countTwice rateTwice
  omega

theorem count_dummy (l00 l10 l01 l11 : Int) (hf : l00 = l10) (ho : l01 = l11) :
    countTwice l00 l10 l01 l11 = 0 := by
  unfold countTwice
  omega

theorem swap_factors (l00 l10 l01 l11 : Int) :
    countTwice l00 l10 l01 l11 = rateTwice l00 l01 l10 l11 := by
  rfl

end JointRouteLoss
