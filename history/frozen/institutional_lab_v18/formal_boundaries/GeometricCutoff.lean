import Std

/- Two arithmetic lemmas copied unchanged (except namespace) from frozen v17
lean/AbsorptionBounds.lean. These are reused results, not new theorem claims. -/
namespace LimitGeometric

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

end LimitGeometric
