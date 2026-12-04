import FiscalReservePlacement
open FiscalReservePlacement

private def a : Account := ⟨1, 1⟩
private def b : Account := ⟨9, 0⟩
private def rows : List Account := [a, b]

private theorem full : Covers rows 1 1 := by
  intro r hr
  simp [rows] at hr
  rcases hr with rfl | rfl <;> decide

example : ¬ Covers rows 1 10 := by
  intro h
  have impossible := h a (by simp [rows])
  change 10 ≤ 1 at impossible
  omega

example (n d : Nat) (h : Covers rows n d) : d ≤ n := by
  simpa using (bound_from_tight_account rows 1 1 n d a (by simp [rows]) (by decide)
    (by decide) full h).2

example : (rows.map Account.need).sum * 1 ≤ 1 * (rows.map Account.due).sum :=
  targeted_lower_bound rows 1 1 full
