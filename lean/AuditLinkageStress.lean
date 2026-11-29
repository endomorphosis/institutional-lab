import Lean

/-! Ranking corruption losses measured in nonnegative integer mass units.
The sorted input and the per-group loss model are assumptions, not empirical claims. -/
namespace AuditLinkageStress

def prefixMass : Nat → List Nat → Nat
  | 0, _ => 0
  | _, [] => 0
  | k + 1, x :: xs => x + prefixMass k xs

/-- A sublist sum, using at most k entries, with no reuse. -/
inductive Pick : Nat → List Nat → Nat → Prop where
  | nil (k) : Pick k [] 0
  | skip : Pick k xs v → Pick k (x :: xs) v
  | take : Pick k xs v → Pick (k + 1) (x :: xs) (x + v)

theorem prefix_attainable (k : Nat) (xs : List Nat) :
    Pick k xs (prefixMass k xs) := by
  induction xs generalizing k with
  | nil => cases k <;> exact Pick.nil _
  | cons x xs ih =>
    cases k with
    | zero =>
      have h : prefixMass 0 xs = 0 := by cases xs <;> rfl
      exact Pick.skip (show Pick 0 xs 0 from by simpa only [h] using ih 0)
    | succ k => exact Pick.take (ih k)

private theorem prefix_step_le (k : Nat) (xs : List Nat) (x : Nat)
    (h : ∀ y ∈ xs, y ≤ x) : prefixMass (k + 1) xs ≤ x + prefixMass k xs := by
  induction k generalizing xs with
  | zero =>
    cases xs with
    | nil => simp [prefixMass]
    | cons y ys => simpa [prefixMass] using h y (by simp)
  | succ k ih =>
    cases xs with
    | nil => simp [prefixMass]
    | cons y ys =>
      have hy := ih ys (fun z hz => h z (by simp [hz]))
      simp only [prefixMass]
      omega

/-- Taking the largest k listed losses is a sharp upper bound. -/
theorem top_k_sharp (sel : Pick k xs v) (ordered : xs.Pairwise (· ≥ ·)) :
    v ≤ prefixMass k xs := by
  induction sel with
  | nil k => cases k <;> simp [prefixMass]
  | @skip k xs v x _ ih =>
    have ⟨h, tail⟩ := List.pairwise_cons.mp ordered
    have bound := ih tail
    cases k with
    | zero => simpa [prefixMass] using bound
    | succ k =>
      exact Nat.le_trans bound (prefix_step_le k xs x h)
  | take _ ih =>
    exact Nat.add_le_add_left (ih (List.pairwise_cons.mp ordered).2) _

end AuditLinkageStress
