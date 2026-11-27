import Std

namespace ReciprocalServiceGrace

/-- Fair role reset and half discount: clear the positive denominator 2^(t+1). -/
def fairNumerator (t : Nat) : Int :=
  15200 - 3800 * ((2^(t+1) : Nat) : Int)

theorem no_delay_strict :
    0 < fairNumerator 0 := by decide

theorem one_period_ties :
    fairNumerator 1 = 0 := by decide

theorem two_or_more_strictly_reverse (t : Nat) (h : 2 ≤ t) :
    fairNumerator t < 0 := by
  have hp := Nat.pow_le_pow_right (by decide : 0 < 2) (show 3 ≤ t+1 by omega)
  change 8 ≤ 2^(t+1) at hp
  unfold fairNumerator
  omega

theorem strict_honor_iff_immediate (t : Nat) :
    0 < fairNumerator t ↔ t = 0 := by
  cases t with
  | zero => exact ⟨fun _ => rfl, fun _ => no_delay_strict⟩
  | succ t =>
    cases t with
    | zero => simp [one_period_ties]
    | succ t =>
      have h := two_or_more_strictly_reverse (t+1+1) (by omega)
      omega

/-- Alternation with d=11/20, after clearing positive denominator
    (20²−11²)*20^(t+1); the period t+1 role depends on parity. -/
def alternatingNumerator (t : Nat) : Int :=
  let vD : Int := 20*((-3800)*20+11*19000)
  let vR : Int := 20*(19000*20-11*3800)
  (11 : Int)^(t+1)*(if t % 2 = 0 then vR else vD) - 3800*(400-121)*(20 : Int)^(t+1)

theorem longer_grace_can_restore_strict_gain :
    alternatingNumerator 1 < 0 ∧ 0 < alternatingNumerator 2 := by decide

end ReciprocalServiceGrace
