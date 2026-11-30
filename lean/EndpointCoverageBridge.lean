import Std

/-! A signed endpoint's full error is its common-route error plus a bridge.
The bridge can contain both named support turnover and unallocated drift.
The bound is for a finite ledger, not for unobserved individual routes. -/

namespace EndpointCoverageBridge

def l1 (xs : List Int) : Nat := (xs.map Int.natAbs).sum

theorem endpoint_bounds (common bridge : Int) :
    (common + bridge).natAbs ≤ common.natAbs + bridge.natAbs ∧
    common.natAbs ≤ (common + bridge).natAbs + bridge.natAbs := by
  constructor
  · exact Int.natAbs_add_le _ _
  · have h := Int.natAbs_add_le (common + bridge) (-bridge)
    have heq : common + bridge + (-bridge) = common := by omega
    rw [heq, Int.natAbs_neg] at h
    exact h

theorem ledger_bounds (xs : List (Int × Int)) :
    l1 (xs.map (fun x => x.1 + x.2)) ≤ l1 (xs.map Prod.fst) + l1 (xs.map Prod.snd) ∧
    l1 (xs.map Prod.fst) ≤ l1 (xs.map (fun x => x.1 + x.2)) + l1 (xs.map Prod.snd) := by
  induction xs with
  | nil => simp [l1]
  | cons x xs ih =>
    have h := endpoint_bounds x.1 x.2
    simp only [l1, List.map_cons, List.sum_cons] at ih ⊢
    constructor <;> omega

end EndpointCoverageBridge
