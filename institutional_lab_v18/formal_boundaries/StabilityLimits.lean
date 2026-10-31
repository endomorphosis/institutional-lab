import Std

namespace StabilityLimits

/-- Exact nonnegative regret for a finite explicitly enumerated deviation set. -/
def regret (base : Int) : List Int → Int
  | [] => 0
  | p :: ps => max (p - base) (regret base ps)

theorem regret_nonnegative (base : Int) (ps : List Int) : 0 ≤ regret base ps := by
  induction ps with
  | nil => simp [regret]
  | cons p ps ih => simp only [regret]; omega

theorem regret_bound_iff (base bound : Int) (ps : List Int) (hb : 0 ≤ bound) :
    regret base ps ≤ bound ↔ ∀ p ∈ ps, p - base ≤ bound := by
  induction ps with
  | nil => simp [regret]; omega
  | cons p ps ih => simp only [regret, Int.max_le, List.mem_cons, forall_eq_or_imp]; exact and_congr Iff.rfl ih

theorem zero_regret_iff (base : Int) (ps : List Int) :
    regret base ps = 0 ↔ ∀ p ∈ ps, p ≤ base := by
  have h := regret_bound_iff base 0 ps (by omega)
  have hn := regret_nonnegative base ps
  constructor
  · intro hz p hp; have := h.mp (by omega) p hp; omega
  · intro hz
    have hl := h.mpr (by intro p hp; have := hz p hp; omega)
    omega

/-- Completeness of the enumerated action set is a necessary bridge to Nash. -/
theorem complete_zero_regret_is_nash {Action : Type} (payoff : Action → Int)
    (base : Int) (ps : List Int) (complete : ∀ a, payoff a ∈ ps)
    (hzero : regret base ps = 0) : ∀ a, payoff a ≤ base := by
  intro a
  exact (zero_regret_iff base ps).mp hzero (payoff a) (complete a)

/-- An omitted profitable action invalidates a finite-screen conclusion. -/
theorem incomplete_screen_counterexample : regret 4 [1, 4, 3] = 0 ∧ (4 : Int) < 5 := by decide

/-- In a neutral symmetric two-strategy game all strategies are Nash, none ESS. -/
def pairNash (rr mr : Int) : Prop := mr ≤ rr
def pairESS (rr mr rm mm : Int) : Prop := mr < rr ∨ (mr = rr ∧ mm < rm)

theorem nash_not_ess : pairNash 0 0 ∧ ¬ pairESS 0 0 0 0 := by
  unfold pairNash pairESS; omega

/-- First n terms of the denominator-cleared geometric polynomial. -/
def geom (a b : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => b^n + a * geom a b n

theorem geom_identity (a b n : Nat) (hab : a ≤ b) :
    (b-a) * geom a b n + a^n = b^n := by
  induction n with
  | zero => simp [geom]
  | succ n ih =>
    have hba : b-a+a = b := by omega
    simp only [geom, Nat.pow_succ]
    rw [Nat.mul_add]
    have hc : (b-a)*(a*geom a b n) = a*((b-a)*geom a b n) := by ac_rfl
    rw [hc, Nat.mul_comm (a^n) a, Nat.add_assoc, ← Nat.mul_add, ih,
      ← Nat.add_mul, hba, Nat.mul_comm]

/-- Arbitrary nonnegative reward magnitudes, at discount a/b; length n uses b^(n-1).
Recursion lists the immediate reward first. -/
def weighted (a b : Nat) : List Nat → Nat
  | [] => 0
  | r :: rs => r * b^rs.length + a * weighted a b rs

theorem weighted_bound (a b cap : Nat) (rs : List Nat)
    (bounded : ∀ r ∈ rs, r ≤ cap) : weighted a b rs ≤ cap * geom a b rs.length := by
  induction rs with
  | nil => simp [weighted, geom]
  | cons r rs ih =>
    have hr := bounded r (by simp)
    have ht := ih (by intro x hx; exact bounded x (by simp [hx]))
    have h1 := Nat.mul_le_mul_right (b^rs.length) hr
    have h2 := Nat.mul_le_mul_left a ht
    simp only [weighted, List.length_cons, geom, Nat.mul_add]
    have hc : a*(cap*geom a b rs.length) = cap*(a*geom a b rs.length) := by ac_rfl
    rw [hc] at h2
    omega

/-- Finite geometric tail bound, with no assertion that actual bank flows are bounded. -/
theorem weighted_tail_bound (a b cap : Nat) (rs : List Nat) (hab : a ≤ b)
    (bounded : ∀ r ∈ rs, r ≤ cap) :
    (b-a)*weighted a b rs ≤ cap*b^rs.length := by
  have h := Nat.mul_le_mul_left (b-a) (weighted_bound a b cap rs bounded)
  have hg := geom_identity a b rs.length hab
  have hg2 : (b-a)*geom a b rs.length ≤ b^rs.length := by omega
  have hh := Nat.mul_le_mul_left cap hg2
  have hc : (b-a)*(cap*geom a b rs.length) = cap*((b-a)*geom a b rs.length) := by ac_rfl
  rw [hc] at h
  exact Nat.le_trans h hh

/-- Checkable discounted certificate for *all* finite tails. Prefix gap is g/q;
rewards in [0,cap], discount a/b, and tail begins at period H. Denominators
are positive when q>0, 0<a<b. The theorem uses only the weaker needed premises.
The winning side can receive zero tail reward: this is the worst-case bound.
The inequality is cleared by q*b^(H+n)*(b-a). -/
theorem discounted_profitable_all_finite_tails
    (a b cap g q H : Nat) (rs : List Nat) (hb : 0 < b) (hab : a < b)
    (bounded : ∀ r ∈ rs, r ≤ cap)
    (certificate : q*b*cap*a^H < g*b^H*(b-a)) :
    q*b*a^H*(b-a)*weighted a b rs < g*b^(H+rs.length)*(b-a) := by
  have ht := weighted_tail_bound a b cap rs (by omega) bounded
  have hl := Nat.mul_le_mul_left (q*b*a^H) ht
  have hm := Nat.mul_lt_mul_of_pos_right certificate (Nat.pow_pos (n := rs.length) hb)
  have e1 : q*b*a^H*((b-a)*weighted a b rs) = q*b*a^H*(b-a)*weighted a b rs := by ac_rfl
  have e2 : q*b*a^H*(cap*b^rs.length) = (q*b*cap*a^H)*b^rs.length := by ac_rfl
  have e3 : g*b^(H+rs.length)*(b-a) = (g*b^H*(b-a))*b^rs.length := by
    rw [Nat.pow_add]; ac_rfl
  rw [e1, e2] at hl
  rw [e3]
  exact Nat.lt_of_le_of_lt hl hm

/-- A positive prefix gap survives every tail whose negative contribution is bounded.
All quantities are already in a common positive denominator. The separate theorem
weighted_tail_bound derives such bounds for bounded rewards; it does not certify
that any particular simulator reward is bounded. -/
theorem profitable_extension (prefixGap tailGain tailLoss bound : Int)
    (lossBound : tailLoss ≤ bound) (gainNonnegative : 0 ≤ tailGain)
    (margin : bound < prefixGap) : 0 < prefixGap + tailGain - tailLoss := by omega

structure Physical where
  food : Int
  population : Int
  deriving Repr, DecidableEq

def viable (s : Physical) : Prop := 0 ≤ s.food ∧ 0 < s.population

def transition (s : Physical) (harvest cost births deaths : Int) : Physical :=
  ⟨s.food + harvest - cost, s.population + births - deaths⟩

/-- Sufficient budget and replacement rules preserve a nonempty viable state. -/
theorem transition_viable (s : Physical) (harvest cost births deaths : Int)
    (hv : viable s) (budget : cost ≤ s.food + harvest) (replacement : deaths ≤ births) :
    viable (transition s harvest cost births deaths) := by
  unfold viable transition at *; simp only at *; omega

/-- Path-level invariant, not a proof that existing stochastic rules enforce the premise. -/
theorem viability_invariant (path : Nat → Physical)
    (hv : viable (path 0))
    (rule : ∀ t, viable (path t) → viable (path (t+1))) : ∀ t, viable (path t) := by
  intro t; induction t with
  | zero => exact hv
  | succ t ih => exact rule t ih

/-- Replacement failure can destroy viability even with unlimited food. -/
theorem resource_sufficiency_not_demographic_viability :
    0 ≤ (transition ⟨100, 1⟩ 100 0 0 1).food ∧
    ¬ viable (transition ⟨100, 1⟩ 100 0 0 1) := by unfold viable transition; decide

/-- Owner can pay barrier cost to avoid a stipulated exit loss. Sanction is
separately counted and occurs with the barrier; no double-counted asset loss. -/
def openReturn (baseline gain exitLoss : Int) := baseline + gain - exitLoss
def barrierReturn (baseline gain cost sanction : Int) := baseline + gain - cost - sanction

theorem barrier_incentive_threshold (baseline gain exitLoss cost sanction : Int) :
    openReturn baseline gain exitLoss < barrierReturn baseline gain cost sanction ↔
      cost + sanction < exitLoss := by unfold openReturn barrierReturn; omega

theorem credible_exit_can_incentivize_blocking :
    openReturn 10 2 4 < barrierReturn 10 2 1 1 := by decide

theorem enforceable_barrier_cost_deterrence (baseline gain exitLoss cost sanction : Int)
    (h : exitLoss ≤ cost + sanction) :
    barrierReturn baseline gain cost sanction ≤ openReturn baseline gain exitLoss := by
  unfold barrierReturn openReturn; omega

/-- A one-live-state killed Markov kernel has live-to-live probability a/b,
live-to-dead (b-a)/b, and dead absorbing. This is an exact finite kernel,
not the simulator's full Markov state space. -/
def liveMassNumerator (a n : Nat) := a^n

theorem killed_kernel_mass_balance (a b mass : Nat) (hab : a ≤ b) :
    a*mass + (b-a)*mass = b*mass := by
  rw [← Nat.add_mul]; congr 1; omega

theorem stationary_live_mass_zero (a b mass : Nat) (hab : a < b)
    (stationary : a*mass = b*mass) : mass = 0 := by
  by_cases h : mass = 0
  · exact h
  have hp : 0 < mass := by omega
  have := Nat.mul_lt_mul_of_pos_right hab hp
  omega

/-- Every finite-time survivor is still in the live state (QSD delta_live),
yet the unconditional survival numerator decays by factor a/b each step.
Both sides share denominator b^(n+1); the strict result holds at every n. -/
theorem quasi_stationary_not_stationary (a b n : Nat) (ha : 0 < a) (hab : a < b) :
    0 < liveMassNumerator a n ∧
    liveMassNumerator a (n+1) < b * liveMassNumerator a n := by
  unfold liveMassNumerator
  constructor
  · exact Nat.pow_pos ha
  · rw [Nat.pow_succ, Nat.mul_comm]
    exact Nat.mul_lt_mul_of_pos_right hab (Nat.pow_pos ha)

end StabilityLimits
