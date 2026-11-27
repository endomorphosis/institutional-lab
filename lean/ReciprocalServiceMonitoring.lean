import Std

namespace ReciprocalServiceMonitoring

/-- With discount 1/2 and fair role resets, let F/D and S/D be the
honor and refusal flag probabilities, with D strictly positive.
The gain is 3800 times this score divided by 2^t * (D + F).
Only the integer score, not the stochastic model, is formalized here. -/
def score (t : Nat) (F S D : Int) : Int :=
  2 * (S - F) - ((2^t : Nat) : Int) * (D + F)

theorem positive_denominator (t : Nat) (F D : Int) (hD : 0 < D) (hF : 0 ≤ F) :
    0 < ((2^t : Nat) : Int) * (D + F) := by
  have hp : 0 < 2^t := Nat.pow_pos (by decide)
  exact Int.mul_pos (by omega) (by omega)

theorem immediate_strict_iff (F S D : Int) :
    0 < score 0 F S D ↔ D + 3 * F < 2 * S := by
  simp [score]
  omega

theorem immediate_false_flag_ceiling (F S D : Int) (hS : S ≤ D) (hF : D ≤ 3 * F) :
    score 0 F S D ≤ 0 := by
  have h := immediate_strict_iff F S D
  omega

theorem immediate_perfect_detection_iff (F D : Int) :
    0 < score 0 F D D ↔ 3 * F < D := by
  have h := immediate_strict_iff F D D
  omega

theorem positive_grace_never_strict (t : Nat) (F S D : Int)
    (ht : 1 ≤ t) (hD : 0 < D) (hF : 0 ≤ F) (hS : S ≤ D) :
    score t F S D ≤ 0 := by
  have hp := Nat.pow_le_pow_right (by decide : 0 < 2) ht
  change 2 ≤ 2^t at hp
  have hm := Int.mul_le_mul_of_nonneg_right
    (show (2 : Int) ≤ ((2^t : Nat) : Int) by omega) (show 0 ≤ D + F by omega)
  unfold score
  omega

theorem one_grace_tie_iff (F S D : Int) (hF : 0 ≤ F) (hS : S ≤ D) :
    score 1 F S D = 0 ↔ F = 0 ∧ S = D := by
  simp [score]
  omega

theorem two_grace_strictly_negative (t : Nat) (F S D : Int)
    (ht : 2 ≤ t) (hD : 0 < D) (hF : 0 ≤ F) (hS : S ≤ D) :
    score t F S D < 0 := by
  have hp := Nat.pow_le_pow_right (by decide : 0 < 2) ht
  change 4 ≤ 2^t at hp
  have hm := Int.mul_le_mul_of_nonneg_right
    (show (4 : Int) ≤ ((2^t : Nat) : Int) by omega) (show 0 ≤ D + F by omega)
  unfold score
  omega

end ReciprocalServiceMonitoring
