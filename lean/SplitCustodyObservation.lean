import Lean

namespace SplitCustodyObservation

inductive Status where
  | confirmed | disconfirmed | unknown
  deriving DecidableEq

open Status

/-- Explicit disagreement dominates; silence never supplies support. -/
def joinEvidence : Status → Status → Status
  | disconfirmed, _ => disconfirmed
  | _, disconfirmed => disconfirmed
  | confirmed, confirmed => confirmed
  | _, _ => unknown

theorem confirmed_iff (office treasury : Status) :
    joinEvidence office treasury = confirmed ↔ office = confirmed ∧ treasury = confirmed := by
  cases office <;> cases treasury <;> simp [joinEvidence]

theorem disconfirmed_iff (office treasury : Status) :
    joinEvidence office treasury = disconfirmed ↔ office = disconfirmed ∨ treasury = disconfirmed := by
  cases office <;> cases treasury <;> simp [joinEvidence]

def continuity : List Status → Status
  | [] => confirmed
  | x :: xs => joinEvidence x (continuity xs)

theorem continuity_confirmed_iff (xs : List Status) :
    continuity xs = confirmed ↔ ∀ x ∈ xs, x = confirmed := by
  induction xs with
  | nil => simp [continuity]
  | cons x tail ih => simp [continuity, confirmed_iff, ih]

theorem continuity_disconfirmed_iff (xs : List Status) :
    continuity xs = disconfirmed ↔ disconfirmed ∈ xs := by
  induction xs with
  | nil => simp [continuity]
  | cons x tail ih =>
    simp only [continuity, disconfirmed_iff, ih, List.mem_cons]
    rw [eq_comm (a := x)]

end SplitCustodyObservation
