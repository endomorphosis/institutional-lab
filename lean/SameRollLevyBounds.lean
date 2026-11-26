import Std

/-! Gross-normalized retention on a frozen roll, with exact common units.
A row's lower-rate cap is relaxed relative to the higher-rate cap. A uniform
upper bound on the relaxation factor is num / den; the rates themselves are
not part of the ledger. The projection back to dollars uses the ratio of
old to current gross claims. -/
namespace SameRollLevyBounds

structure Parcel where
  gross : Nat
  currentCap : Nat
  oldCap : Nat

def current (r : Parcel) : Nat := min r.gross r.currentCap
def old (r : Parcel) : Nat := min r.gross r.oldCap
def total (f : Parcel → Nat) (rs : List Parcel) : Nat := (rs.map f).sum
def admissible (num den : Nat) (r : Parcel) : Prop :=
  r.currentCap ≤ r.oldCap ∧ r.oldCap * den ≤ r.currentCap * num

/-- On a common total-rate basis, fixed competing claims reduce the cap relaxation. -/
theorem rival_relaxation_le_no_rivals (a b r : Nat) (rates : a ≤ b) :
    (b + r) * a ≤ (a + r) * b := by
  simp only [Nat.add_mul]
  have h := Nat.mul_le_mul_left r rates
  rw [Nat.mul_comm b a]
  omega

theorem parcel_bounds (num den : Nat) (r : Parcel) (ratio : den ≤ num)
    (h : admissible num den r) :
    current r ≤ old r ∧ old r ≤ r.gross ∧ old r * den ≤ current r * num := by
  unfold current old
  refine ⟨by have hh := h.1; omega, Nat.min_le_left _ _, ?_⟩
  by_cases hg : r.gross ≤ r.currentCap
  · rw [Nat.min_eq_left hg]
    have h1 := Nat.mul_le_mul_right den (Nat.min_le_left r.gross r.oldCap)
    have h2 := Nat.mul_le_mul_left r.gross ratio
    omega
  · rw [Nat.min_eq_right (by omega : r.currentCap ≤ r.gross)]
    have h1 := Nat.mul_le_mul_right den (Nat.min_le_right r.gross r.oldCap)
    exact Nat.le_trans h1 h.2

/-- Old normalized retention lies between current retention and the two bounds. -/
theorem aggregate_bounds (num den : Nat) (rs : List Parcel) (ratio : den ≤ num)
    (h : ∀ r ∈ rs, admissible num den r) :
    total current rs ≤ total old rs ∧ total old rs ≤ total Parcel.gross rs ∧
      total old rs * den ≤ total current rs * num := by
  induction rs with
  | nil => simp [total]
  | cons r tail ih =>
    obtain ⟨h1, h2, h3⟩ := parcel_bounds num den r ratio (h r (by simp))
    obtain ⟨t1, t2, t3⟩ := ih (fun q hm => h q (by simp [hm]))
    simp only [total, List.map_cons, List.sum_cons, Nat.add_mul] at *
    omega

/-- A population with uniform retention attains the upper bound after rescaling. -/
theorem uniform_attains_upper (g t num den : Nat) (ht : t ≤ g) (hr : den ≤ num) :
    let rs : List Parcel := [⟨g * den, t * den, t * num⟩]
    (∀ r ∈ rs, admissible num den r) ∧
    total Parcel.gross rs = g * den ∧ total current rs = t * den ∧
    total old rs = min (g * den) (t * num) := by
  have hm := Nat.mul_le_mul_right den ht
  have hc := Nat.mul_le_mul_left t hr
  simp only [List.mem_singleton, forall_eq, total, List.map_cons, List.map_nil,
    List.sum_cons, List.sum_nil, Nat.add_zero, current, old, Nat.min_eq_right hm]
  refine ⟨⟨hc, ?_⟩, trivial, trivial, trivial⟩
  simpa only [Nat.mul_assoc, Nat.mul_comm num den] using (Nat.le_refl (t * (den * num)))

/-- A mix of fully and never retained parcels attains the lower bound. -/
theorem extreme_mix_attains_lower (g t num den : Nat) (ht : t ≤ g) (hr : den ≤ num) :
    let rs : List Parcel := [⟨t * den, t * den, t * num⟩, ⟨(g-t) * den, 0, 0⟩]
    (∀ r ∈ rs, admissible num den r) ∧
    total Parcel.gross rs = g * den ∧ total current rs = t * den ∧
    total old rs = t * den := by
  have hc := Nat.mul_le_mul_left t hr
  have hsplit : t + (g-t) = g := by omega
  simp [admissible, hc, Nat.mul_assoc, Nat.mul_comm num den, total, current, old, Nat.min_eq_left hc, ← Nat.add_mul, hsplit]

end SameRollLevyBounds
