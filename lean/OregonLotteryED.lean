import Std

/-! Accounting for the Oregon ED fixture. These statements do not estimate
regressions or establish any effect of insurance, queue policy, or monarchy. -/
namespace OregonLotteryED

def ind (b : Bool) : Int := if b then 1 else 0

def people (seen : (Bool × Bool) → Bool) : List (Bool × Bool) → Int
  | [] => 0
  | visits :: tail => ind (seen visits) + people seen tail

theorem any_visit_overlap (rows : List (Bool × Bool)) :
    people Prod.fst rows + people Prod.snd rows =
      people (fun a => a.1 || a.2) rows + people (fun a => a.1 && a.2) rows := by
  induction rows with
  | nil => rfl
  | cons row rest ih =>
    rcases row with ⟨i, o⟩
    cases i <;> cases o <;> simp only [people, Bool.false_or, Bool.true_or,
      Bool.false_and, Bool.true_and, ind, Bool.false_eq_true, ↓reduceIte] <;> omega

/-- Two disjoint encounter categories, distinct from two overlapping
    categories of people who ever used them. -/
theorem raw_encounters_add (rows : List (Nat × Nat)) :
    (rows.map (fun v => v.1 + v.2)).sum =
      (rows.map Prod.fst).sum + (rows.map Prod.snd).sum := by
  induction rows with
  | nil => rfl
  | cons _ _ ih => simp only [List.map_cons, List.sum_cons]; omega

def capResidual (i o : Int) : Int := min (i + o) 44 - (min i 18 + min o 40)

/-- Capped total minus the separately capped parts, per person. -/
theorem cap_residual_range (i o : Int) (hi : 0 ≤ i) (ho : 0 ≤ o) :
    -14 ≤ capResidual i o ∧ capResidual i o ≤ 26 := by
  unfold capResidual
  simp only [Int.min_def]
  split <;> split <;> split <;> omega

theorem cap_residual_examples :
    capResidual 18 40 = -14 ∧ capResidual 44 0 = 26 ∧ capResidual 2 3 = 0 := by decide

/-- A nearest rounding cell of half a unit in a doubled integer lattice. -/
theorem contrast_rounding_bound (x y z a b c : Int)
    (hx : 2*a-1 ≤ x ∧ x ≤ 2*a+1)
    (hy : 2*b-1 ≤ y ∧ y ≤ 2*b+1)
    (hz : 2*c-1 ≤ z ∧ z ≤ 2*c+1) :
    2*(a-b-c)-3 ≤ x-y-z ∧ x-y-z ≤ 2*(a-b-c)+3 := by omega

theorem reported_residuals :
    (101 : Int) - (-6) - 105 = 2 ∧ (408 : Int) - (-23) - 425 = 6 ∧
    (84 : Int) - (-9) - 95 = -2 ∧ (22 : Int) + (-3) - 19 = 0 := by decide

theorem reported_raw_counts :
    (14084 : Nat) + 1932 = 16016 ∧ (15020 : Nat) + 9626 = 24646 := by decide

end OregonLotteryED
