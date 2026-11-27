import Std

namespace AuditExportUnits

/-- Each list entry counts comparison rows sharing one distinct card key. -/
def extraRows (rows : List Nat) : Nat :=
  (rows.map (fun k => k - 1)).sum

theorem workload_decomposition (rows : List Nat)
    (h : ∀ k ∈ rows, 0 < k) :
    rows.sum = rows.length + extraRows rows := by
  induction rows with
  | nil => simp [extraRows]
  | cons k tail ih =>
    have hk := h k (by simp)
    have ht := ih (fun a ha => h a (by simp [ha]))
    unfold extraRows at *
    simp only [List.sum_cons, List.length_cons, List.map_cons]
    omega

/-- When the second export retains every comparison, its only row and
    card growth is the increment, not an additional independent snapshot. -/
theorem pinned_snapshot_accounting :
    190781 = 5538 + 185243 ∧
    191363 = 5553 + 185810 ∧
    191363 = 190781 + 582 ∧ 5553 = 5538 + 15 := by decide

end AuditExportUnits
