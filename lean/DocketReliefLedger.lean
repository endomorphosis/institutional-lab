import Lean

namespace DocketReliefLedger

theorem two_queue_conservation
    (openBefore arrivals openAfter closed oldAuthorized approvals
     newAuthorized delivered : Nat)
    (hd : openBefore + arrivals = openAfter + closed)
    (hr : oldAuthorized + approvals = newAuthorized + delivered)
    (ha : approvals ≤ closed) :
    openAfter + newAuthorized + delivered + (closed - approvals) =
      openBefore + arrivals + oldAuthorized := by
  omega

theorem delivered_bounded_by_available_authorizations
    (oldAuthorized approvals newAuthorized delivered closed : Nat)
    (hr : oldAuthorized + approvals = newAuthorized + delivered)
    (ha : approvals ≤ closed) :
    delivered ≤ oldAuthorized + closed := by
  omega

theorem timely_cannot_exceed_delivered
    (timely late outstanding openQualifying qualifying : Nat)
    (hq : timely + late + outstanding + openQualifying = qualifying) :
    timely ≤ timely + late ∧ timely + late ≤ qualifying := by
  omega

theorem extra_nonaged_pending_can_dilute_share
    (aged pending extra : Nat)
    (ha : 0 < aged) (he : 0 < extra) :
    aged * pending < aged * (pending + extra) := by
  rw [Nat.mul_add]
  have h := Nat.mul_pos ha he
  omega

end DocketReliefLedger
