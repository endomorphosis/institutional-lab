import Std

/-! For a list of already observed input rows with nonempty outcome support,
count the tight rowwise interval without assigning selection probabilities.
No theorem here couples rows into alternative trajectories. -/
namespace CoalitionOutcomeSupport

inductive Support where
  | onlyOther
  | mixed
  | onlyLawful
  deriving DecidableEq

def lower : Support → Nat
  | .onlyLawful => 1
  | _ => 0

def upper : Support → Nat
  | .onlyOther => 0
  | _ => 1

/-- A local selection records the binary lawful-installation indicator
for every included row. The empty-support rows are outside this domain. -/
def Admissible : List Support → List Nat → Prop
  | [], [] => True
  | row :: rows, x :: xs => lower row ≤ x ∧ x ≤ upper row ∧ Admissible rows xs
  | _, _ => False

def minChoices (rows : List Support) : List Nat := rows.map lower
def maxChoices (rows : List Support) : List Nat := rows.map upper

theorem lower_le_upper (row : Support) : lower row ≤ upper row := by
  cases row <;> decide

theorem admissible_total_bounds (rows : List Support) (selected : List Nat)
    (h : Admissible rows selected) :
    (minChoices rows).sum ≤ selected.sum ∧ selected.sum ≤ (maxChoices rows).sum := by
  induction rows generalizing selected with
  | nil =>
    cases selected with
    | nil => simp [minChoices, maxChoices]
    | cons x xs => exact False.elim h
  | cons r rs ih =>
    cases selected with
    | nil => exact False.elim h
    | cons x xs =>
      change lower r ≤ x ∧ x ≤ upper r ∧ Admissible rs xs at h
      obtain ⟨hlo, hhi⟩ := ih xs h.2.2
      change lower r + (minChoices rs).sum ≤ x + xs.sum ∧
        x + xs.sum ≤ upper r + (maxChoices rs).sum
      exact ⟨Nat.add_le_add h.1 hlo, Nat.add_le_add h.2.1 hhi⟩

/-- The extremes are attained by independent local choices on this fixed
list, not necessarily by a consistent equilibrium selection rule over time. -/
theorem rowwise_extremes_attained (rows : List Support) :
    Admissible rows (minChoices rows) ∧ Admissible rows (maxChoices rows) := by
  induction rows with
  | nil => exact ⟨True.intro, True.intro⟩
  | cons r rs ih =>
    exact ⟨⟨Nat.le_refl _, lower_le_upper r, ih.1⟩,
      ⟨lower_le_upper r, Nat.le_refl _, ih.2⟩⟩

end CoalitionOutcomeSupport
