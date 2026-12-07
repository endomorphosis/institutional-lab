import Lean

namespace ExitGuarantorClock

/-- All four cells are expressed in an arbitrary common positive mass scale. -/
theorem four_cells_feasible_iff (n p1 p2 q : Int) :
    (0 ≤ q ∧ 0 ≤ p1 - q ∧ 0 ≤ p2 - q ∧ 0 ≤ n - p1 - p2 + q) ↔
      (max 0 (p1 + p2 - n) ≤ q ∧ q ≤ min p1 p2) := by
  omega

theorem marginals_and_mass (n p1 p2 q : Int) :
    (p1 - q) + q = p1 ∧ (p2 - q) + q = p2 ∧
       (n - p1 - p2 + q) + (p1 - q) + (p2 - q) + q = n := by omega

theorem extra_exit_is_bridge_cell (p1 p2 q : Int) :
    (p2 + (p1 - q)) - p2 = p1 - q := by omega

theorem extra_is_antitone (p1 q1 q2 : Int) (h : q1 ≤ q2) :
    p1 - q2 ≤ p1 - q1 := by omega

theorem margin_difference (g baseline loss extra : Int) :
    g - (baseline + loss * extra) - (g - baseline) = -(loss * extra) := by omega

theorem positive_loss_strengthens (g baseline loss extra : Int)
    (hl : 0 ≤ loss) (he : 0 ≤ extra) :
    g - (baseline + loss * extra) ≤ g - baseline := by
  have h := Int.mul_nonneg hl he
  omega

theorem negative_loss_weakens (g baseline loss extra : Int)
    (hl : loss ≤ 0) (he : 0 ≤ extra) :
    g - baseline ≤ g - (baseline + loss * extra) := by
  have h := Int.mul_nonpos_of_nonpos_of_nonneg hl he
  omega

end ExitGuarantorClock
