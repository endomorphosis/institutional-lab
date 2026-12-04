import Std

namespace AppealFixedHorizon

inductive Disposition where
  | affirmed | partialRemand | full | other | unclassified
  deriving DecidableEq

structure Appeal where
  closed : Option (Nat × Disposition)

def byHorizon (h : Nat) (selected : Disposition → Bool) (row : Appeal) : Nat :=
  match row.closed with
  | none => 0
  | some (duration, disposition) =>
      if duration ≤ h ∧ selected disposition = true then 1 else 0

def count (h : Nat) (selected : Disposition → Bool) (rows : List Appeal) : Nat :=
  (rows.map (byHorizon h selected)).sum

def allClosed (_ : Disposition) : Bool := true

def reversal : Disposition → Bool
  | .partialRemand | .full => true
  | _ => false

private theorem indicator_order (h k : Nat) (selected eligible : Disposition → Bool)
    (row : Appeal) (later : h ≤ k)
    (subset : ∀ d, selected d = true → eligible d = true) :
    byHorizon h selected row ≤ byHorizon k eligible row := by
  cases row with
  | mk closed =>
    cases closed with
    | none => simp [byHorizon]
    | some record =>
      obtain ⟨duration, d⟩ := record
      simp only [byHorizon]
      split
      · rename_i included
        have keep := subset d included.2
        simp [Nat.le_trans included.1 later, keep]
      · exact Nat.zero_le _

theorem count_order (h k : Nat) (selected eligible : Disposition → Bool)
    (rows : List Appeal) (later : h ≤ k)
    (subset : ∀ d, selected d = true → eligible d = true) :
    count h selected rows ≤ count k eligible rows := by
  induction rows with
  | nil => simp [count]
  | cons row rows ih =>
    simpa only [count, List.map_cons, List.sum_cons] using
      Nat.add_le_add (indicator_order h k selected eligible row later subset) ih

theorem cumulative_reversal (h k : Nat) (rows : List Appeal) (later : h ≤ k) :
    count h reversal rows ≤ count k reversal rows :=
  count_order h k reversal reversal rows later (fun _ keep => keep)

theorem reversal_le_closed (h : Nat) (rows : List Appeal) :
    count h reversal rows ≤ count h allClosed rows :=
  count_order h h reversal allClosed rows (Nat.le_refl h) (fun _ _ => rfl)

end AppealFixedHorizon
