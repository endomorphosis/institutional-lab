import Lean

namespace PatentReopenClock

def bind (active sameCycle seenReceipt confirmed : Bool) (atDay : Nat) : Option Nat :=
  if active && sameCycle && seenReceipt && confirmed then some atDay else none

def reset (_ : Option Nat) : Option Nat := none

def elapsed (trigger : Option Nat) (cutoff issue : Nat) : Option Nat :=
  trigger.map (fun _ => issue-cutoff)

theorem binding_iff (a c r f : Bool) (atDay : Nat) :
    bind a c r f atDay = some atDay ↔ a = true ∧ c = true ∧ r = true ∧ f = true := by
  cases a <;> cases c <;> cases r <;> cases f <;> simp [bind]

theorem stale_receipt_never_binds (a r f : Bool) (atDay : Nat) :
    bind a false r f atDay = none := by simp [bind]

theorem unconfirmed_requirements_never_bind (a c r : Bool) (atDay : Nat) :
    bind a c r false atDay = none := by simp [bind]

theorem reset_loses_bound_date (old : Option Nat) (cutoff issue : Nat) :
    elapsed (reset old) cutoff issue = none := by rfl

theorem missing_is_not_zero (cutoff issue : Nat) :
    elapsed none cutoff issue ≠ some 0 := by simp [elapsed]

theorem on_time_is_zero (trigger cutoff issue : Nat) (h : issue ≤ cutoff) :
    elapsed (some trigger) cutoff issue = some 0 := by
  simp [elapsed, Nat.sub_eq_zero_of_le h]

theorem historical_scored_ordinals :
    elapsed (some 0) 733068 733098 = some 30 ∧
    elapsed (some 0) 732246 733098 = some 852 ∧
    elapsed (some 0) 733006 733098 = some 92 ∧
    elapsed (some 0) 733066 733098 = some 32 := by decide

end PatentReopenClock
