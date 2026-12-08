import Lean

namespace GervaisRecallJoint

def support3 : List Nat → Nat
  | [] => 0
  | x :: xs => (if 3 ≤ x then 1 else 0) + support3 xs

theorem at_least_three_moment_lower (xs : List Nat)
    (rows : ∀ x ∈ xs, x ≤ 4) :
    xs.sum ≤ 2 * xs.length + 2 * support3 xs := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have h := rows x (by simp)
    have t := ih (fun y hy => rows y (by simp [hy]))
    by_cases q : 3 ≤ x <;> simp [q, support3] <;> omega

theorem at_least_three_moment_upper (xs : List Nat) :
    3 * support3 xs ≤ xs.sum := by
  induction xs with
  | nil => decide
  | cons x xs ih => by_cases q : 3 ≤ x <;> simp [q, support3] <;> omega

theorem at_least_three_gervais_outer (xs : List Nat)
    (rows : ∀ x ∈ xs, x ≤ 4) (n : xs.length = 446) (s : xs.sum = 1102) :
    105 ≤ support3 xs ∧ support3 xs ≤ 367 := by
  have lower := at_least_three_moment_lower xs rows
  have upper := at_least_three_moment_upper xs
  omega

def yesAt (m bit : Nat) : Nat := if (m / (2 ^ bit)) % 2 = 1 then 1 else 0

def margins (masks : List Nat) : List Nat :=
  [0, 1, 2, 3].map fun bit => (masks.map fun m => yesAt m bit).sum

def unanimous (masks : List Nat) : Nat := (masks.filter (· == 15)).length

theorem equal_margins_different_unanimity :
    margins [15, 15, 0, 0] = margins [3, 3, 12, 12] ∧
    unanimous [15, 15, 0, 0] = 2 ∧ unanimous [3, 3, 12, 12] = 0 := by decide

theorem returned_ballot_majority_not_fixed_by_range
    (n lo hi : Nat) (a : lo ≤ n / 2) (b : n / 2 + 1 ≤ hi) :
    ¬ (n / 2 + 1 ≤ lo) ∧ ¬ (hi ≤ n / 2) := by omega

end GervaisRecallJoint
