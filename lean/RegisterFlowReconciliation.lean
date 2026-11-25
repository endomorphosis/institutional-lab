import Std.Tactic

namespace RegisterFlowReconciliation

/-- Closing-stock residual after recorded arrivals and placements. -/
def residual (start arrivals housed finish : Int) : Int :=
  start + arrivals - housed - finish

/-- A signed net flow r from general to priority cancels when summed. -/
def Compatible (g p r otherG otherP : Int) : Prop :=
  0 ≤ otherG ∧ 0 ≤ otherP ∧ otherG+r = g ∧ otherP-r = p

theorem reclassification_cancels (g p r otherG otherP : Int)
    (h : Compatible g p r otherG otherP) :
    otherG + otherP = g + p := by
  unfold Compatible at h
  omega

theorem sharp_signed_range (g p r : Int) :
    (∃ otherG otherP, Compatible g p r otherG otherP) ↔ -p ≤ r ∧ r ≤ g := by
  unfold Compatible
  constructor
  · rintro ⟨a, b, h⟩
    omega
  · intro h
    exact ⟨g-r, p+r, by omega⟩

theorem published_arithmetic :
    residual 48307 9688 1979 46904 = 9112 ∧
    residual 7573 8657 6278 9428 = 524 ∧
    residual 55880 18345 8257 56332 = 9636 := by
  decide

end RegisterFlowReconciliation
