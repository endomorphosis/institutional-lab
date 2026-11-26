import Std

namespace OregonParcelCompression

def netIncrease (parksBefore parksAfter childBefore childAfter : Int) : Int :=
  parksAfter - parksBefore - (childBefore - childAfter)

def jointCharge (headroom claims : Int) : Int := min headroom claims

theorem reimbursement_leaves_only_joint_increment
    (parksBefore parksAfter childBefore childAfter : Int) :
    netIncrease parksBefore parksAfter childBefore childAfter =
      (parksAfter + childAfter) - (parksBefore + childBefore) := by
  unfold netIncrease
  omega

theorem binding_both_times_yields_zero
    (parksBefore parksAfter childBefore childAfter headroom : Int)
    (prior : parksBefore + childBefore = headroom)
    (next : parksAfter + childAfter = headroom) :
    netIncrease parksBefore parksAfter childBefore childAfter = 0 := by
  rw [reimbursement_leaves_only_joint_increment, prior, next]
  omega

theorem parcel_limits_no_more_than_aggregate
    (h1 h2 c1 c2 : Int) :
    jointCharge h1 c1 + jointCharge h2 c2 ≤ jointCharge (h1+h2) (c1+c2) := by
  unfold jointCharge
  omega

theorem after_equal_claims_uneven_can_waste_headroom
    (small big claim : Int) (hs : small < claim) (hb : claim < big) :
    jointCharge small claim + jointCharge big claim <
      jointCharge (small+big) (claim+claim) := by
  unfold jointCharge
  omega

end OregonParcelCompression
