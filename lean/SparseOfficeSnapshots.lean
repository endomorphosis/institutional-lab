import Std

namespace SparseOfficeSnapshots

variable {α : Type} [DecidableEq α]

def endHere (a b : Option α) : Nat :=
  if a.isSome && a != b then 1 else 0

def endCount (a : Option α) : List (Option α) → Nat
  | [] => 0
  | b :: tail => endHere a b + endCount b tail

def finish (a : Option α) : List (Option α) → Option α
  | [] => a
  | b :: tail => finish b tail

theorem occupied_unchanged_if_zero (x : α) (tail : List (Option α))
    (h : endCount (some x) tail = 0) : finish (some x) tail = some x := by
  induction tail with
  | nil => rfl
  | cons b tail ih =>
    simp only [endCount] at h
    have hz : endHere (some x) b = 0 := by omega
    have same : b = some x := by
      by_cases he : some x = b
      · exact he.symm
      · simp [endHere, he] at hz
    subst b
    have ht : endCount (some x) tail = 0 := by omega
    exact ih ht

theorem snapshot_lower_bound (start : Option α) (tail : List (Option α)) :
    endHere start (finish start tail) ≤ endCount start tail := by
  cases start with
  | none => simp [endHere]
  | some x =>
    by_cases h : endCount (some x) tail = 0
    · simp [endHere, occupied_unchanged_if_zero x tail h, h]
    · unfold endHere
      split <;> omega

theorem gap_accounting (truthA truthB sparseA sparseB : Int) :
    (truthA - truthB) - (sparseA - sparseB) = (truthA - sparseA) - (truthB - sparseB) := by omega

def calendarCounts : List (Option α × List (Option α)) → Nat × Nat
  | [] => (0, 0)
  | (start, tail) :: rest =>
    let counts := calendarCounts rest
    (endHere start (finish start tail) + counts.1, endCount start tail + counts.2)

theorem matched_calendar_refinement (windows : List (Option α × List (Option α))) :
    (calendarCounts windows).1 ≤ (calendarCounts windows).2 := by
  induction windows with
  | nil => simp [calendarCounts]
  | cons window rest ih =>
    obtain ⟨start, tail⟩ := window
    exact Nat.add_le_add (snapshot_lower_bound start tail) ih

end SparseOfficeSnapshots
