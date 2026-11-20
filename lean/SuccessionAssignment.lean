import Std

namespace SuccessionAssignment

structure Turnover where
  enacted : Bool
  aligned : Bool
  deposed : Bool

def confirmed (r : Turnover) : Bool :=
  r.enacted && r.aligned && !r.deposed

def depositions (rows : List Turnover) : Nat :=
  (rows.filter (fun r => r.deposed)).length

theorem confirmed_excludes_deposition (r : Turnover) (h : confirmed r = true) :
    r.deposed = false := by
  cases r with
  | mk enacted aligned deposed => cases enacted <;> cases aligned <;> cases deposed <;> simp_all [confirmed]

theorem confirmed_group_has_zero_events (rows : List Turnover) :
    depositions (rows.filter confirmed) = 0 := by
  induction rows with
  | nil => rfl
  | cons r tail ih =>
    cases hr : confirmed r with
    | false => simpa [List.filter_cons, hr] using ih
    | true =>
      have hd := confirmed_excludes_deposition r hr
      simp [depositions, List.filter_cons, hr, hd] at ih ⊢
      exact ih

end SuccessionAssignment
