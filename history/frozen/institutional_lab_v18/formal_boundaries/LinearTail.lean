import StabilityLimits

namespace StabilityLimits

/-- Discounted numerator for the envelope A+B*t over n periods. -/
def linearWeighted (a b A B : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => A*b^n + a*linearWeighted a b (A+B) B n

/-- The list satisfies a linearly growing bound from its first period onward. -/
def linearlyBounded (A B : Nat) : List Nat → Prop
  | [] => True
  | r :: rs => r ≤ A ∧ linearlyBounded (A+B) B rs

theorem weighted_linear_envelope (a b A B : Nat) (rs : List Nat)
    (bounded : linearlyBounded A B rs) :
    weighted a b rs ≤ linearWeighted a b A B rs.length := by
  induction rs generalizing A with
  | nil => simp [weighted, linearWeighted]
  | cons r rs ih =>
    have hr := bounded.1
    have ht := ih (A+B) bounded.2
    have h1 := Nat.mul_le_mul_right (b^rs.length) hr
    have h2 := Nat.mul_le_mul_left a ht
    simp only [weighted, linearWeighted, List.length_cons]
    omega

theorem linear_coefficient_identity (a b A B : Nat) (hab : a ≤ b) :
    (b-a)^2*A + a*((b-a)*(A+B)+a*B) = b*((b-a)*A+a*B) := by
  have hb : b = a+(b-a) := by omega
  calc
    _ = (a+(b-a))*((b-a)*A+a*B) := by
      simp only [Nat.pow_succ, Nat.pow_zero, Nat.one_mul, Nat.add_mul, Nat.mul_add]
      ac_rfl
    _ = _ := by rw [← hb]

/-- Finite-tail bound with linearly growing rewards; no fixed-cap assumption. -/
theorem linear_weighted_bound (a b A B n : Nat) (hab : a ≤ b) :
    (b-a)^2 * linearWeighted a b A B n ≤ ((b-a)*A+a*B)*b^n := by
  induction n generalizing A with
  | zero => simp [linearWeighted]
  | succ n ih =>
    have ht := Nat.mul_le_mul_left a (ih (A+B))
    rw [linearWeighted, Nat.mul_add, Nat.pow_succ b n]
    have hc : (b-a)^2*(a*linearWeighted a b (A+B) B n) =
        a*((b-a)^2*linearWeighted a b (A+B) B n) := by ac_rfl
    rw [hc]
    have hfull := Nat.add_le_add_left ht ((b-a)^2*(A*b^n))
    have he : (b-a)^2*(A*b^n) + a*(((b-a)*(A+B)+a*B)*b^n) =
        ((b-a)*A+a*B)*(b^n*b) := by
      rw [← Nat.mul_assoc ((b-a)^2) A, ← Nat.mul_assoc a, ← Nat.add_mul,
        linear_coefficient_identity a b A B hab]
      ac_rfl
    rw [he] at hfull
    exact hfull

theorem arbitrary_linear_tail_bound (a b A B : Nat) (rs : List Nat)
    (hab : a ≤ b) (bounded : linearlyBounded A B rs) :
    (b-a)^2 * weighted a b rs ≤ ((b-a)*A+a*B)*b^rs.length := by
  exact Nat.le_trans (Nat.mul_le_mul_left ((b-a)^2)
    (weighted_linear_envelope a b A B rs bounded))
    (linear_weighted_bound a b A B rs.length hab)

/-- Tail starts at absolute time H. A+B*t bounds adverse reward differences.
The strict check certifies all finite continuations after clearing denominators. -/
theorem linear_discounted_profitable_all_finite_tails
    (a b A B g q H : Nat) (rs : List Nat) (hb : 0 < b) (hab : a < b)
    (bounded : linearlyBounded (A+B*H) B rs)
    (certificate : q*b*a^H*((b-a)*(A+B*H)+a*B) < g*b^H*(b-a)^2) :
    q*b*a^H*(b-a)^2*weighted a b rs < g*b^(H+rs.length)*(b-a)^2 := by
  have ht := arbitrary_linear_tail_bound a b (A+B*H) B rs (by omega) bounded
  have hl := Nat.mul_le_mul_left (q*b*a^H) ht
  have hm := Nat.mul_lt_mul_of_pos_right certificate (Nat.pow_pos (n := rs.length) hb)
  have e1 : q*b*a^H*((b-a)^2*weighted a b rs) = q*b*a^H*(b-a)^2*weighted a b rs := by ac_rfl
  have e2 : q*b*a^H*(((b-a)*(A+B*H)+a*B)*b^rs.length) =
      (q*b*a^H*((b-a)*(A+B*H)+a*B))*b^rs.length := by ac_rfl
  have e3 : g*b^(H+rs.length)*(b-a)^2 = (g*b^H*(b-a)^2)*b^rs.length := by
    rw [Nat.pow_add]; ac_rfl
  rw [e1, e2] at hl
  rw [e3]
  exact Nat.lt_of_le_of_lt hl hm

/-- Inventory growth bound: internal transfers must already be canceled from
this aggregate ledger. The step premise must be established from actual rules. -/
theorem inventory_linear_bound (inventory : Nat → Nat) (I G : Nat)
    (initial : inventory 0 ≤ I)
    (growth : ∀ t, inventory (t+1) ≤ inventory t + G) :
    ∀ t, inventory t ≤ I+G*t := by
  intro t
  induction t with
  | zero => simpa using initial
  | succ t ih =>
    have hs := growth t
    rw [Nat.mul_succ]
    omega

/-- A gross-flow bound must count repeated receipts and financing, not just
net conservation. Given that bound, signed owner flow has the same envelope. -/
theorem gross_flows_bound_signed_net (credits debits envelope : Int)
    (hc : 0 ≤ credits) (hd : 0 ≤ debits)
    (hcu : credits ≤ envelope) (hdu : debits ≤ envelope) :
    -envelope ≤ credits-debits ∧ credits-debits ≤ envelope := by omega

/-- Comparing two signed-flow arms doubles a symmetric single-arm envelope. -/
theorem two_arm_adverse_width (left right envelope : Int)
    (hl : -envelope ≤ left) (hr : right ≤ envelope) :
    right-left ≤ 2*envelope := by omega

end StabilityLimits
