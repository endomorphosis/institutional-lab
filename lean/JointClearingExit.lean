import Std

namespace JointClearingExit

def Coupling (n b c j : Nat) : Prop :=
  ∃ none onlyB onlyC : Nat,
    none + onlyB + onlyC + j = n ∧ onlyB + j = b ∧ onlyC + j = c

/-- Exact feasible overlap counts, including both endpoints. -/
theorem sharp_overlap (n b c j : Nat) :
    Coupling n b c j ↔ b + c - n ≤ j ∧ j ≤ min b c := by
  simp only [Coupling, Nat.le_min]
  constructor
  · rintro ⟨x, y, z, hs, hy, hz⟩
    omega
  · rintro ⟨lo, ub, uc⟩
    refine ⟨n + j - (b + c), b - j, c - j, ?_, ?_, ?_⟩ <;> omega

/-- Total departure mass is linear even when departure counts co-move. -/
theorem total_departure_mass (none onlyB onlyC j n b c : Nat)
    (h : none + onlyB + onlyC + j = n ∧ onlyB + j = b ∧ onlyC + j = c) :
    onlyB + onlyC + 2*j = b + c := by
  omega

theorem any_departure_mass (b c j : Nat) (hb : j ≤ b) (hc : j ≤ c) :
    (b-j) + (c-j) + j = b + c - j := by omega

theorem any_nonincreasing (b c j k : Nat) (h : j ≤ k) :
    b + c - k ≤ b + c - j := by omega

/-- The nonlinearity matters only when a fixed threshold loss is specified. -/
def loss (b c j per fixed : Nat) (twoRequired : Bool) : Nat :=
  per * (b + c) + fixed * (if twoRequired then j else b + c - j)

theorem any_loss_nonincreasing (b c j k per fixed : Nat) (h : j ≤ k) :
    loss b c k per fixed false ≤ loss b c j per fixed false := by
  unfold loss
  simp only [Bool.false_eq_true, if_false]
  exact Nat.add_le_add_left (Nat.mul_le_mul_left fixed (any_nonincreasing b c j k h)) _

theorem both_loss_nondecreasing (b c j k per fixed : Nat) (h : j ≤ k) :
    loss b c j per fixed true ≤ loss b c k per fixed true := by
  unfold loss
  simp only [if_true]
  exact Nat.add_le_add_left (Nat.mul_le_mul_left fixed h) _

/-- Same mean, opposite strict comparisons against fixed gains, and a tie. -/
theorem frozen_signs :
    loss 2 2 2 2 4 false < 20 ∧ loss 2 2 1 2 4 false = 20 ∧
    20 < loss 2 2 0 2 4 false ∧
    loss 2 2 0 2 4 true < 12 ∧ loss 2 2 1 2 4 true = 12 ∧
    12 < loss 2 2 2 2 4 true := by decide

end JointClearingExit
