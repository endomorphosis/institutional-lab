import Std

namespace ClaimLossTiming

/-- Four nonnegative cells in a common probability denominator. -/
def Feasible (n p q j : Nat) : Prop :=
  ∃ lossLate noLossEarly noLossLate : Nat,
    j + lossLate = p ∧ j + noLossEarly = q ∧
    j + lossLate + noLossEarly + noLossLate = n

/-- This is constructive: from admissible overlap the other three cells
    are uniquely given by the marginal totals and the population total. -/
theorem feasible_iff (n p q j : Nat) :
    Feasible n p q j ↔ p + q - n ≤ j ∧ j ≤ min p q := by
  constructor
  · rintro ⟨a, b, c, hp, hq, ht⟩
    constructor
    · omega
    · exact Nat.le_min.mpr ⟨by omega, by omega⟩
  · rintro ⟨hl, hh⟩
    have hjp : j ≤ p := Nat.le_trans hh (Nat.min_le_left _ _)
    have hjq : j ≤ q := Nat.le_trans hh (Nat.min_le_right _ _)
    exact ⟨p-j, q-j, n+j-(p+q), by omega, by omega, by omega⟩

/-- Loss weights are expressed on a common nonnegative scale. Earlier
    observation matters here only if it is earlier economic incidence. -/
def weightedLoss (p j late premium : Nat) : Nat :=
  late * p + premium * j

theorem sharp_bounds (n p q late premium : Nat) (hp : p ≤ n) (hq : q ≤ n) :
    let lo := p+q-n
    let hi := min p q
    Feasible n p q lo ∧ Feasible n p q hi ∧
      ∀ j, Feasible n p q j →
        weightedLoss p lo late premium ≤ weightedLoss p j late premium ∧
        weightedLoss p j late premium ≤ weightedLoss p hi late premium := by
  dsimp
  have h₁ : p+q-n ≤ p := by omega
  have h₂ : p+q-n ≤ q := by omega
  have hh := Nat.le_min.mpr ⟨h₁, h₂⟩
  refine ⟨(feasible_iff _ _ _ _).mpr ⟨Nat.le_refl _, hh⟩,
    (feasible_iff _ _ _ _).mpr ⟨hh, Nat.le_refl _⟩, ?_⟩
  intro j hj
  obtain ⟨hl, hu⟩ := (feasible_iff _ _ _ _).mp hj
  exact ⟨Nat.add_le_add_left (Nat.mul_le_mul_left premium hl) _,
    Nat.add_le_add_left (Nat.mul_le_mul_left premium hu) _⟩

/-- One exact common-scale witness: divide both sides by 10^7*40000.
    The current cash is bracketed by late-only versus early-only loss. -/
theorem opposite_sign_witness :
    4782969 * 6561 < 846100 * 40000 ∧
    846100 * 40000 < 4782969 * 10000 := by
  decide

end ClaimLossTiming
