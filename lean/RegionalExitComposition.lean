import Std

/-! Two exchangeable classes with independent eligibility bounds. The outside
headcount is fixed; each class has a bounded number who can go outside.
Exposure weights are exact common-denominator units and the high type's
additional exposure is nonnegative. -/
namespace RegionalExitComposition

def lower (outside lowHi highLo : Nat) : Nat := max highLo (outside - lowHi)
def upper (outside lowLo highHi : Nat) : Nat := min highHi (outside - lowLo)

def feasible (outside lowLo lowHi highLo highHi high : Nat) : Prop :=
  high ≤ outside ∧ highLo ≤ high ∧ high ≤ highHi ∧
    lowLo ≤ outside - high ∧ outside - high ≤ lowHi

def weighted (outside lowWeight premium high : Nat) : Nat :=
  outside * lowWeight + high * premium

/-- The low class's requirement must itself be feasible at the observed count. -/
theorem composition_iff (outside lowLo lowHi highLo highHi z : Nat)
    (lowRoom : lowLo ≤ outside) :
    feasible outside lowLo lowHi highLo highHi z ↔
      lower outside lowHi highLo ≤ z ∧ z ≤ upper outside lowLo highHi := by
  unfold feasible lower upper
  omega

theorem composition_endpoints (outside lowLo lowHi highLo highHi : Nat)
    (lowRoom : lowLo ≤ outside)
    (overlap : lower outside lowHi highLo ≤ upper outside lowLo highHi) :
    feasible outside lowLo lowHi highLo highHi (lower outside lowHi highLo) ∧
    feasible outside lowLo lowHi highLo highHi (upper outside lowLo highHi) := by
  constructor
  · exact (composition_iff _ _ _ _ _ _ lowRoom).mpr ⟨Nat.le_refl _, overlap⟩
  · exact (composition_iff _ _ _ _ _ _ lowRoom).mpr ⟨overlap, Nat.le_refl _⟩

/-- Bounds on composition give sharp bounds on weighted exposure. -/
theorem weighted_bounds (outside lowLo lowHi highLo highHi z lowWeight premium : Nat)
    (h : feasible outside lowLo lowHi highLo highHi z) :
    weighted outside lowWeight premium (lower outside lowHi highLo) ≤
      weighted outside lowWeight premium z ∧
    weighted outside lowWeight premium z ≤
      weighted outside lowWeight premium (upper outside lowLo highHi) := by
  have room : lowLo ≤ outside := Nat.le_trans h.2.2.2.1 (Nat.sub_le _ _)
  obtain ⟨hl, hh⟩ := (composition_iff _ _ _ _ _ _ room).mp h
  exact ⟨Nat.add_le_add_left (Nat.mul_le_mul_right premium hl) _,
    Nat.add_le_add_left (Nat.mul_le_mul_right premium hh) _⟩

/-- Equal exposure eliminates this source of ambiguity. -/
theorem equal_weight_invariance (outside lowWeight x y : Nat) :
    weighted outside lowWeight 0 x = weighted outside lowWeight 0 y := by
  simp [weighted]

end RegionalExitComposition
