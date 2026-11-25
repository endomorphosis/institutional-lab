import Std.Tactic

namespace WaitPlacementSensitivity

/-- All variables are numerators after clearing positive common denominators.
    If the maximum conditional probability is feasible, possible crossing is
    equivalent to strict crossing there. -/
theorem possible_iff_upper_crosses (feasible : Nat → Prop) (p hi cutoff : Nat)
    (hhi : feasible hi) (hbound : ∀ q, feasible q → q ≤ hi) :
    (∃ q, feasible q ∧ cutoff < p*q) ↔ cutoff < p*hi := by
  constructor
  · rintro ⟨q, hq, hcross⟩
    exact Nat.lt_of_lt_of_le hcross (Nat.mul_le_mul_left p (hbound q hq))
  · intro h
    exact ⟨hi, hhi, h⟩

/-- Equality at an open lower endpoint suffices for a strict crossing. -/
theorem open_lower_guarantees (p lo q cutoff : Nat) (hp : 0 < p)
    (hlo : lo < q) (hcut : cutoff ≤ p*lo) :
    cutoff < p*q := by
  exact Nat.lt_of_le_of_lt hcut (Nat.mul_lt_mul_of_pos_left hlo hp)

/-- Exact placement threshold for possible crossing with the five-year
    maximum q = 9297/10000 and cutoff c = 31/35. The supplied p is n/d. -/
theorem five_year_threshold (n d : Nat) :
    31 * (10000*d) < 35 * (9297*n) ↔ 62000*d < 65079*n := by
  constructor <;> intro h <;> omega

end WaitPlacementSensitivity
