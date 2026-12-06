import Std.Tactic

/-! Scaled endpoint regrets for a binary action. The value is fixed before
the action draw. These are integer arithmetic facts, not a CPS data proof. -/
namespace MixedExitRegret

def worst (a b retained extracted : Nat) : Nat :=
  max (retained * a) (extracted * b)

/-- An equalizer minimizes endpoint regret over allocations of the same mass. -/
theorem balanced_optimal (a b r e x y : Nat)
    (hsum : r + e = x + y) (hbal : r * a = e * b) :
    worst a b r e ≤ worst a b x y := by
  unfold worst
  rw [← hbal, Nat.max_self]
  by_cases h : r ≤ x
  · exact Nat.le_trans (Nat.mul_le_mul_right a h) (Nat.le_max_left _ _)
  · rw [hbal]
    have hy : e ≤ y := by omega
    exact Nat.le_trans (Nat.mul_le_mul_right b hy) (Nat.le_max_right _ _)

theorem equalizer_value (a b : Nat) : worst a b b a = a * b := by
  unfold worst
  rw [Nat.mul_comm b a, Nat.max_self]

/-- For retained/extracted numerators r/e with denominator d, the
exact lower bound is ab/(a+b) by cross multiplication. This compares
any rational mixture when d>0 and a+b>0, not just one choice of grid. -/
theorem any_denominator (a b r e d : Nat) (hsum : r + e = d) :
    d * (a * b) ≤ (a + b) * worst a b r e := by
  have hm : d * b + d * a = (a + b) * r + (a + b) * e := by
    rw [← Nat.mul_add, ← Nat.mul_add, hsum]
    ac_rfl
  have hb : (d * b) * a = (d * a) * b := by ac_rfl
  have h := balanced_optimal a b (d * b) (d * a) ((a + b) * r) ((a + b) * e) hm hb
  unfold worst at h ⊢
  have h1 : d * b * a = d * (a * b) := by ac_rfl
  have h2 : d * a * b = d * (a * b) := by ac_rfl
  rw [h1, h2, Nat.max_self, Nat.mul_assoc, Nat.mul_assoc] at h
  rcases Nat.le_total (r * a) (e * b) with hle | hle
  · rw [Nat.max_eq_right hle]
    rwa [Nat.max_eq_right (Nat.mul_le_mul_left (a + b) hle)] at h
  · rw [Nat.max_eq_left hle]
    rwa [Nat.max_eq_left (Nat.mul_le_mul_left (a + b) hle)] at h

/-- If both actions can lose, the equalizer strictly beats the pure minimax
regret, in common-denominator units. -/
theorem strict_interior_improvement (a b : Nat) (ha : 0 < a) (hb : 0 < b) :
    a * b < (a + b) * min a b := by
  rcases Nat.le_total a b with h | h
  · rw [Nat.min_eq_left h, Nat.mul_comm a b]
    exact Nat.mul_lt_mul_of_pos_right (by omega) ha
  · rw [Nat.min_eq_right h]
    exact Nat.mul_lt_mul_of_pos_right (by omega) hb

end MixedExitRegret
