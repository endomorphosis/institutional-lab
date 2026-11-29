import Std

/-! Sharp counting bounds for partially observed agreement labels.
The unknown labels may be filled arbitrarily; no missingness model is used. -/
namespace MobilityAgreement

def knownMatches : List (Option Bool × Bool) → Nat
  | [] => 0
  | (some true, _) :: xs => knownMatches xs + 1
  | _ :: xs => knownMatches xs

def unknownCount : List (Option Bool × Bool) → Nat
  | [] => 0
  | (none, _) :: xs => unknownCount xs + 1
  | _ :: xs => unknownCount xs

/-- The second coordinate supplies a value only when agreement was unknown. -/
def completedMatches : List (Option Bool × Bool) → Nat
  | [] => 0
  | (label, fill) :: xs =>
      completedMatches xs + if label.getD fill then 1 else 0

def fillAll (value : Bool) (xs : List (Option Bool × Bool)) : List (Option Bool × Bool) :=
  xs.map (fun p => (p.1, value))

theorem completion_bounds (xs : List (Option Bool × Bool)) :
    knownMatches xs ≤ completedMatches xs ∧
      completedMatches xs ≤ knownMatches xs + unknownCount xs := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    obtain ⟨label, fill⟩ := x
    cases label with
    | none =>
      cases fill <;> simp [knownMatches, unknownCount, completedMatches, Option.getD] <;> omega
    | some label =>
      cases label <;> simp [knownMatches, unknownCount, completedMatches, Option.getD] <;> omega

theorem lower_attained (xs : List (Option Bool × Bool)) :
    completedMatches (fillAll false xs) = knownMatches xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨label, fill⟩ := x
    cases label with
    | none => simp [fillAll, completedMatches, knownMatches, Option.getD] at *; exact ih
    | some label => cases label <;> simp [fillAll, completedMatches, knownMatches, Option.getD] at * <;> omega

theorem upper_attained (xs : List (Option Bool × Bool)) :
    completedMatches (fillAll true xs) = knownMatches xs + unknownCount xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨label, fill⟩ := x
    cases label with
    | none => simp [fillAll, completedMatches, knownMatches, unknownCount, Option.getD] at *; omega
    | some label => cases label <;> simp [fillAll, completedMatches, knownMatches, unknownCount, Option.getD] at * <;> omega

end MobilityAgreement
