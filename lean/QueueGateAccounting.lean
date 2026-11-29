import Std

namespace QueueGateAccounting

/-- Additive receipt equation avoids silently truncating an inconsistent ledger. -/
def Balanced (opening arrivals departures occupied : Nat) : Prop :=
  opening + arrivals = occupied + departures

theorem capacity_iff_ledger
    (opening arrivals departures occupied incoming cap : Nat)
    (h : Balanced opening arrivals departures occupied) :
    occupied + incoming ≤ cap ↔
      opening + arrivals + incoming ≤ cap + departures := by
  unfold Balanced at h
  omega

/-- Holding opening, incoming household size and cap fixed, a blocked arm has
strictly larger net arrivals than an arm which clears this physical gate. -/
theorem blocked_has_larger_net_inflow
    (opening arrivalsClear departuresClear occupiedClear
      arrivalsBlocked departuresBlocked occupiedBlocked incoming cap : Nat)
    (clearBalance : Balanced opening arrivalsClear departuresClear occupiedClear)
    (blockedBalance : Balanced opening arrivalsBlocked departuresBlocked occupiedBlocked)
    (clear : occupiedClear + incoming ≤ cap)
    (blocked : cap < occupiedBlocked + incoming) :
    arrivalsClear + departuresBlocked < arrivalsBlocked + departuresClear := by
  unfold Balanced at *
  omega

end QueueGateAccounting
