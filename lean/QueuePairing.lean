import Std

/-! Paired binary crossing counts on a common opening cohort.
This does not say that a particular queue ordering raises crossing rates. -/
namespace QueuePairing

def bit (b : Bool) : Nat := if b then 1 else 0

def baseline : List (Bool × Bool) → Nat
  | [] => 0
  | (a, _) :: xs => bit a + baseline xs

def reversed : List (Bool × Bool) → Nat
  | [] => 0
  | (_, b) :: xs => bit b + reversed xs

def gains : List (Bool × Bool) → Nat
  | [] => 0
  | (a, b) :: xs => bit (!a && b) + gains xs

def losses : List (Bool × Bool) → Nat
  | [] => 0
  | (a, b) :: xs => bit (a && !b) + losses xs

theorem paired_balance (xs : List (Bool × Bool)) :
    baseline xs + gains xs = reversed xs + losses xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨a, b⟩ := x
    cases a <;> cases b <;> simp [baseline, reversed, gains, losses, bit] <;> omega

theorem equal_aggregate_iff_balanced_changes (xs : List (Bool × Bool)) :
    baseline xs = reversed xs ↔ gains xs = losses xs := by
  have h := paired_balance xs
  omega

end QueuePairing
