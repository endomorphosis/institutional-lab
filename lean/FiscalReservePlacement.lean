import Std

namespace FiscalReservePlacement

structure Account where
  due : Nat
  need : Nat

-- A common nonnegative rate num/den funds each account according to its due.
-- The caller supplies a positive denominator and nonnegative local needs.
def Covers (rows : List Account) (num den : Nat) : Prop :=
  ∀ row ∈ rows, row.need * den ≤ num * row.due

-- A clearing candidate with a positive-due tight account is minimal among
-- all clearing common rates (including rates with a different denominator).
theorem bound_from_tight_account (rows : List Account) (num den otherNum otherDen : Nat)
    (row : Account) (member : row ∈ rows) (positive : 0 < row.due)
    (tight : row.need * den = num * row.due)
    (candidate : Covers rows num den) (other : Covers rows otherNum otherDen) :
    Covers rows num den ∧ num * otherDen ≤ otherNum * den := by
  refine ⟨candidate, ?_⟩
  apply Nat.le_of_mul_le_mul_left _ positive
  calc
    row.due * (num * otherDen) = (num * row.due) * otherDen := by ac_rfl
    _ = (row.need * den) * otherDen := by rw [tight]
    _ = den * (row.need * otherDen) := by ac_rfl
    _ ≤ den * (otherNum * row.due) := Nat.mul_le_mul_left den (other row member)
    _ = row.due * (otherNum * den) := by ac_rfl

-- Summing the pointwise funding inequalities proves that common-rate funding
-- cannot beat the targeted amount (the sum of independently required needs).
theorem targeted_lower_bound (rows : List Account) (num den : Nat)
    (feasible : Covers rows num den) :
    (rows.map Account.need).sum * den ≤ num * (rows.map Account.due).sum := by
  induction rows with
  | nil => simp
  | cons row rows ih =>
    have hrow := feasible row (List.mem_cons_self ..)
    have htail : Covers rows num den :=
      fun r hr => feasible r (List.mem_cons_of_mem _ hr)
    simpa only [List.map_cons, List.sum_cons, Nat.add_mul, Nat.mul_add] using
      Nat.add_le_add hrow (ih htail)

end FiscalReservePlacement
