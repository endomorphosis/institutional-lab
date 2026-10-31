import Std

namespace AbsorptionBounds

/-- An exact denominator-cleared geometric-versus-harmonic bound. -/
theorem geometricHarmonic (a k : Nat) :
    (a + k + 1) * a^k ≤ (a + 1)^(k+1) := by
  induction k with
  | zero => simp
  | succ k ih =>
    have h := Nat.mul_le_mul_right (a+1) ih
    simp only [Nat.pow_succ] at *
    simp only [Nat.add_mul, Nat.mul_add, Nat.mul_assoc, Nat.mul_one, Nat.one_mul] at *
    simp only [Nat.mul_comm, Nat.mul_left_comm, Nat.mul_assoc] at *
    omega

/-- For every rational tolerance p/q > 0, an explicit tail cutoff.
The encoded ratio is a^k/(a+1)^k, and k >= (a+1)*q suffices. -/
theorem rationalTailCutoff (a p q k : Nat) (hp : 0 < p) (hq : 0 < q)
    (hk : (a+1)*q ≤ k) : q * a^k < p * (a+1)^k := by
  have hbase : q * a^k < (a+1)^k := by
    by_cases ha : a = 0
    · subst a
      have hkpos : 0 < k := by simp only [Nat.zero_add, Nat.one_mul] at hk; omega
      simp [Nat.zero_pow hkpos]
    · have ha' : 0 < a := by omega
      have hcoef : (a+1)*q < a+k+1 := by omega
      have hmul := Nat.mul_lt_mul_of_pos_right hcoef (Nat.pow_pos (n := k) ha')
      have hb := geometricHarmonic a k
      have hc := Nat.lt_of_lt_of_le hmul hb
      rw [Nat.pow_succ] at hc
      have hc' : (a+1)*(q*a^k) < (a+1)*(a+1)^k := by
        simpa only [Nat.mul_comm, Nat.mul_left_comm, Nat.mul_assoc] using hc
      exact Nat.lt_of_mul_lt_mul_left hc'
  have hp' : 1 ≤ p := hp
  have hm := Nat.mul_le_mul_right ((a+1)^k) hp'
  simp only [Nat.one_mul] at hm
  exact Nat.lt_of_lt_of_le hbase hm

/-- A bounded exact-weight survival recurrence has a geometric envelope.
This is an arithmetic abstraction, not a probability-space construction. -/
theorem recurrenceEnvelope (s : Nat → Nat) (a : Nat)
    (h0 : s 0 ≤ 1) (hstep : ∀ k, s (k+1) ≤ a * s k) :
    ∀ k, s k ≤ a^k := by
  intro k
  induction k with
  | zero => simpa using h0
  | succ k ih =>
    have hm := Nat.mul_le_mul_left a ih
    have ht := Nat.le_trans (hstep k) hm
    simpa only [Nat.pow_succ, Nat.mul_comm] using ht

/-- Combining the recurrence and explicit cutoff gives an exact rational tail bound. -/
theorem recurrenceRationalTail (s : Nat → Nat) (a p q k : Nat)
    (h0 : s 0 ≤ 1) (hstep : ∀ j, s (j+1) ≤ a * s j)
    (hp : 0 < p) (hq : 0 < q) (hk : (a+1)*q ≤ k) :
    q * s k < p * (a+1)^k := by
  exact Nat.lt_of_le_of_lt
    (Nat.mul_le_mul_left q (recurrenceEnvelope s a h0 hstep k))
    (rationalTailCutoff a p q k hp hq hk)

end AbsorptionBounds
