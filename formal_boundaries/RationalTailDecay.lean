import LinearTail
import GeometricCutoff

namespace RationalTailDecay
open StabilityLimits

theorem pow_mono_base (a b n : Nat) (hab : a ≤ b) : a^n ≤ b^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.pow_succ, Nat.pow_succ]
    exact Nat.mul_le_mul ih hab

theorem general_geometric_cutoff (a b q m : Nat) (hab : a < b)
    (hq : 0 < q) (hm : (a+1)*q ≤ m) : q*a^m < b^m := by
  have h := LimitGeometric.rationalTailCutoff a 1 q m (by decide) hq hm
  simp only [Nat.one_mul] at h
  exact Nat.lt_of_lt_of_le h (pow_mono_base (a+1) b m (by omega))

/-- A polynomial factor can be absorbed by half of a geometric tail. -/
theorem linear_factor_bound (a b m : Nat) (hab : a < b) :
    m*a^m ≤ (a+1)*b^m := by
  have h := LimitGeometric.geometricHarmonic a m
  have h1 := Nat.mul_le_mul_right (a^m) (show m ≤ a+m+1 by omega)
  have h2 := pow_mono_base (a+1) b m (by omega)
  have h3 := Nat.mul_le_mul_left (a+1) h2
  rw [Nat.pow_succ] at h
  have h4 : (a+m+1)*a^m ≤ (a+1)*(a+1)^m := by simpa only [Nat.mul_comm] using h
  exact Nat.le_trans h1 (Nat.le_trans h4 h3)

def linearConstant (a b A B : Nat) := (b-a)*A+a*B+2*(b-a)*B*(a+1)

theorem split_linear_envelope (a b A B m : Nat) (hab : a < b) :
    a^(m+m)*((b-a)*(A+B*(m+m))+a*B) ≤
      linearConstant a b A B * b^m * a^m := by
  have hp := pow_mono_base a b m (by omega)
  have hf := linear_factor_bound a b m hab
  have h0 := Nat.mul_le_mul_right (a^m) hp
  have h1 := Nat.mul_le_mul_right (a^m) hf
  have h2 := Nat.mul_le_mul_left ((b-a)*A+a*B) h0
  have h3 := Nat.mul_le_mul_left (2*(b-a)*B) h1
  have heL : a^(m+m)*((b-a)*(A+B*(m+m))+a*B) =
      ((b-a)*A+a*B)*(a^m*a^m) + (2*(b-a)*B)*((m*a^m)*a^m) := by
    rw [Nat.pow_add]
    simp only [Nat.add_mul, Nat.mul_add, Nat.two_mul]
    ac_rfl
  have heR : linearConstant a b A B*b^m*a^m =
      ((b-a)*A+a*B)*(b^m*a^m) + (2*(b-a)*B)*(((a+1)*b^m)*a^m) := by
    unfold linearConstant
    simp only [Nat.add_mul, Nat.mul_add, Nat.mul_one, Nat.one_mul]
    ac_rfl
  rw [heL, heR]
  exact Nat.add_le_add h2 h3

def cutoff (a b A B K : Nat) := (a+1)*(K*b*linearConstant a b A B+1)

/-- Constructive rational decay of the linear tail envelope, at H=2*cutoff.
This is a statement of exact inequalities, not a constructed real-series limit. -/
theorem linear_envelope_rational_decay (a b A B K : Nat) (hab : a < b) :
    let m := cutoff a b A B K
    K*b*a^(m+m)*((b-a)*(A+B*(m+m))+a*B) < b^(m+m)*(b-a)^2 := by
  dsimp only
  let m := cutoff a b A B K
  let C := linearConstant a b A B
  have hc := general_geometric_cutoff a b (K*b*C+1) m hab (by omega) (by exact Nat.le_refl _)
  have hp : K*b*C*a^m < b^m := by
    have hle := Nat.mul_le_mul_right (a^m) (show K*b*C ≤ K*b*C+1 by omega)
    exact Nat.lt_of_le_of_lt hle hc
  have hb : 0 < b := by omega
  have hm := Nat.mul_lt_mul_of_pos_right hp (Nat.pow_pos (n := m) hb)
  have hs := Nat.mul_le_mul_left (K*b) (split_linear_envelope a b A B m hab)
  have he : K*b*(C*b^m*a^m) = (K*b*C*a^m)*b^m := by ac_rfl
  change K*b*(a^(m+m)*((b-a)*(A+B*(m+m))+a*B)) ≤ K*b*(C*b^m*a^m) at hs
  rw [he] at hs
  have hs2 := Nat.lt_of_le_of_lt hs hm
  have hd : 1 ≤ (b-a)^2 := Nat.pow_pos (by omega)
  have hlast := Nat.mul_le_mul_left (b^(m+m)) hd
  simp only [Nat.mul_one] at hlast
  rw [← Nat.pow_add] at hs2
  have goal := Nat.lt_of_lt_of_le hs2 hlast
  simpa only [Nat.mul_assoc] using goal

/-- Uniform finite-tail smallness, with all geometric denominators cleared.
For K>0 this means every admissible finite tail starting at H is <1/K. -/
theorem uniform_finite_linear_tail_small (a b A B K : Nat) (hab : a < b) :
    ∃ H, ∀ rs : List Nat, linearlyBounded (A+B*H) B rs →
      K*b*a^H*weighted a b rs < b^(H+rs.length) := by
  let m := cutoff a b A B K
  refine ⟨m+m, ?_⟩
  intro rs bounded
  have hc := linear_envelope_rational_decay a b A B K hab
  have hp := linear_discounted_profitable_all_finite_tails a b A B 1 K (m+m) rs
    (by omega) hab bounded (by simpa only [Nat.one_mul] using hc)
  simp only [Nat.one_mul] at hp
  have he : K*b*a^(m+m)*(b-a)^2*weighted a b rs =
      (K*b*a^(m+m)*weighted a b rs)*(b-a)^2 := by ac_rfl
  rw [he] at hp
  exact Nat.lt_of_mul_lt_mul_right hp

/-- Exact rational tendency to zero for the killed-chain survival ratio a^n/b^n.
No probability space or correspondence to the ABM is asserted. -/
theorem survival_rational_tends_zero (a b K : Nat) (hab : a < b) :
    ∃ n, K*a^n < b^n := by
  let n := (a+1)*(K+1)
  refine ⟨n, ?_⟩
  have h := general_geometric_cutoff a b (K+1) n hab (by omega) (Nat.le_refl _)
  exact Nat.lt_of_le_of_lt
    (Nat.mul_le_mul_right (a^n) (show K ≤ K+1 by omega)) h

end RationalTailDecay
