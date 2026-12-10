import Std

/-! Identification bounds for a synthetic plan-to-owner routing ledger. -/
namespace PartdReassignment

def possible (moves active external activeExternal : Int) : Prop :=
  0 ≤ activeExternal ∧
  0 ≤ active - activeExternal ∧
  0 ≤ external - activeExternal ∧
  0 ≤ moves - active - external + activeExternal

theorem overlap_exact (m a e x : Int) :
    possible m a e x ↔ max 0 (a + e - m) ≤ x ∧ x ≤ min a e := by
  unfold possible
  omega

theorem owner_loss_not_identified (m a : Int) (h₁ : 0 ≤ a) (h₂ : a ≤ m) :
    possible m a 0 0 ∧ possible m a m a := by
  unfold possible
  omega

theorem even_owner_total_can_leave_active_route_unidentified
    (m a e : Int) (h₀ : 0 < a) (h₁ : a ≤ e) (h₂ : a + e ≤ m) :
    possible m a e 0 ∧ possible m a e a := by
  unfold possible
  omega

theorem four_cells_partition_moves (m a e x : Int) :
    (a - x) + x + (m - a - e + x) + (e - x) = m := by
  omega

/-- Per-unit retained owner exposure under the explicitly held toy billing rule. -/
theorem owner_loss_only_external (population moves active external x : Int) :
    population - ((population - moves) + (active - x) +
      (moves - active - external + x)) = external := by
  omega

theorem printed_january_split : (960 : Int) = 24 * 40 ∧ 936 = 24 * 39 ∧ 20 + 4 = 24 := by
  decide

end PartdReassignment
