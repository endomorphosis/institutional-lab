import Std

namespace FoiaClosure

-- Nonnegative cells of a two-by-two table with fixed marginals.
def Feasible (total fast granted joint : Int) : Prop :=
    0 ≤ joint ∧ 0 ≤ fast - joint ∧ 0 ≤ granted - joint ∧
      0 ≤ total - fast - granted + joint

theorem sharp_characterization (total fast granted joint : Int) :
    Feasible total fast granted joint ↔
      max 0 (fast + granted - total) ≤ joint ∧ joint ≤ min fast granted := by
  unfold Feasible
  omega

theorem endpoint_witnesses (total fast granted : Int)
    (hf : 0 ≤ fast ∧ fast ≤ total) (hg : 0 ≤ granted ∧ granted ≤ total) :
    Feasible total fast granted (max 0 (fast + granted - total)) ∧
      Feasible total fast granted (min fast granted) := by
  constructor <;> rw [sharp_characterization] <;> omega

theorem stratum_bounds (n₁ f₁ g₁ j₁ n₂ f₂ g₂ j₂ : Int)
    (h₁ : Feasible n₁ f₁ g₁ j₁) (h₂ : Feasible n₂ f₂ g₂ j₂) :
    max 0 (f₁ + g₁ - n₁) + max 0 (f₂ + g₂ - n₂) ≤ j₁ + j₂ ∧
      j₁ + j₂ ≤ min f₁ g₁ + min f₂ g₂ := by
  rw [sharp_characterization] at h₁ h₂
  omega

end FoiaClosure
