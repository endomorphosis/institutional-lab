import Lean

namespace GervaisRecallAlignment

def atLeastTwo : List Nat → Nat
  | [] => 0
  | x :: xs => (if 2 ≤ x then 1 else 0) + atLeastTwo xs

theorem council_moment_cap (xs : List Nat) (bounded : ∀ x ∈ xs, x ≤ 3) :
    xs.sum ≤ xs.length + 2 * atLeastTwo xs := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    have head := bounded x (by simp)
    have tail := ih (fun y hy => bounded y (by simp [hy]))
    by_cases h : 2 ≤ x <;> simp [atLeastTwo, h] <;> omega

theorem totals_force_eighteen (mayorYes : List Nat)
    (bounded : ∀ x ∈ mayorYes, x ≤ 3)
    (size : mayorYes.length = 272) (outsideYes : Nat)
    (outsideCap : outsideYes ≤ 3 * 174)
    (total : mayorYes.sum + outsideYes = 830) :
    18 ≤ atLeastTwo mayorYes := by
  have maxInside := council_moment_cap mayorYes bounded
  omega

theorem non_yes_scaled_contrast (x y : Int) (lx : 18 ≤ x) (ux : x ≤ 272)
    (ly : 0 ≤ y) (uy : y ≤ 174) :
    -(127 * 348) ≤ 174 * x - 272 * y ∧ 174 * x - 272 * y ≤ 174 * 272 := by omega

theorem explicit_no_scaled_contrast (x y : Int) (lx : 18 ≤ x) (ux : x ≤ 272)
    (ly : 0 ≤ y) (uy : y ≤ 169) :
    -(127 * 338) ≤ 169 * x - 272 * y ∧ 169 * x - 272 * y ≤ 169 * 272 := by omega

theorem both_signs_at_abstract_endpoints :
    174 * (18 : Int) - 272 * 174 < 0 ∧ 174 * (272 : Int) - 272 * 0 > 0 ∧
    169 * (18 : Int) - 272 * 169 < 0 ∧ 169 * (272 : Int) - 272 * 0 > 0 := by decide

end GervaisRecallAlignment
