import Std

namespace ReceiptCalibrationGate

/-- Abstract interned field identities. None means unknown, not a wildcard. -/
def fieldsMatch : List (Option Nat) → List (Option Nat) → Bool
  | [], [] => true
  | some l :: ls, some r :: rs => (l == r) && fieldsMatch ls rs
  | _, _ => false

inductive Evidence where
  | published
  | conditionalBound
  | synthetic
  deriving DecidableEq

def descriptive : Evidence → List (Option Nat) → List (Option Nat) → Bool
  | .published, source, target => fieldsMatch source target
  | _, _, _ => false

def canFit (_ : Evidence) (_ _ : List (Option Nat)) : Bool := false

theorem descriptive_requires_published (e : Evidence) (xs ys : List (Option Nat))
    (h : descriptive e xs ys = true) : e = .published := by
  cases e <;> simp_all [descriptive]

theorem matched_fields_equal (xs ys : List (Option Nat))
    (h : fieldsMatch xs ys = true) : xs = ys := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp_all [fieldsMatch]
  | cons x xs ih =>
    cases ys with
    | nil => cases x <;> simp_all [fieldsMatch]
    | cons y ys =>
      cases x <;> cases y <;> simp_all [fieldsMatch] <;> exact ih ys h.2

theorem matched_fields_known (xs ys : List (Option Nat))
    (h : fieldsMatch xs ys = true) : none ∉ xs := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    cases ys with
    | nil => cases x <;> simp_all [fieldsMatch]
    | cons y ys =>
      cases x <;> cases y <;> simp_all [fieldsMatch] <;> exact ih ys h.2

theorem equal_known_fields_match (xs : List (Option Nat)) (known : none ∉ xs) :
    fieldsMatch xs xs = true := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases x <;> simp_all [fieldsMatch]

theorem published_known_match_iff (xs ys : List (Option Nat)) :
    descriptive .published xs ys = true ↔ xs = ys ∧ none ∉ xs := by
  constructor
  · intro h
    exact ⟨matched_fields_equal xs ys h, matched_fields_known xs ys h⟩
  · rintro ⟨rfl, known⟩
    exact equal_known_fields_match xs known

theorem synthetic_cannot_match (xs ys : List (Option Nat)) :
    descriptive .synthetic xs ys = false := by rfl

theorem fitting_never_authorized (e : Evidence) (xs ys : List (Option Nat)) :
    canFit e xs ys = false := by rfl

end ReceiptCalibrationGate
