import Std

namespace FoiaAppealBridge

-- A balanced administrative ledger has both new and carried-in closures.
theorem new_closures (opening arrivals closed ending oldClosed oldPending : Int)
    (stock : opening + arrivals = closed + ending)
    (split : opening = oldClosed + oldPending) :
    closed - oldClosed = arrivals - (ending - oldPending) := by omega

theorem excess_closures_not_all_arrivals
    (opening arrivals closed ending oldClosed oldPending : Int)
    (stock : opening + arrivals = closed + ending)
    (split : opening = oldClosed + oldPending)
    (excess : arrivals < closed) (newPending : oldPending < ending) :
    arrivals < closed ∧ closed - oldClosed < arrivals := by omega

theorem outcome_bounds (matchedYes matchedNo missing unresolved yes : Int):
    (∃ extra : Int, 0 ≤ extra ∧ extra ≤ missing + unresolved ∧ yes = matchedYes + extra) ↔
    matchedYes ≤ yes ∧ yes ≤ (matchedYes + matchedNo + missing + unresolved) - matchedNo := by
  constructor
  · intro ⟨extra, hlo, hhi, heq⟩
    omega
  · intro h
    exact ⟨yes - matchedYes, by omega, by omega, by omega⟩

end FoiaAppealBridge
