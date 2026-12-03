import Std

/-! Arithmetic of a qualifying account review under the scoped fixture.
No claims here decide applicability, actual collection or execution. -/
namespace ProtectedBalance

def protectedAmount (balance benefits : Nat) : Nat := min balance benefits

def excess (balance benefits : Nat) : Nat := balance - protectedAmount balance benefits

def accountNotice (balance benefits : Nat) : Prop :=
  0 < protectedAmount balance benefits ∧ 0 < excess balance benefits

theorem amount_partition (balance benefits : Nat) :
    protectedAmount balance benefits ≤ benefits ∧
    protectedAmount balance benefits + excess balance benefits = balance := by
  unfold excess protectedAmount
  simp only [Nat.min_def]
  split <;> omega

/-- For this nonnegative arithmetic in the applicable branch, a positive
protected amount and a positive excess coincide with this strict range. -/
theorem notice_exact_range (balance benefits : Nat) :
    accountNotice balance benefits ↔ 0 < benefits ∧ benefits < balance := by
  unfold accountNotice excess protectedAmount
  simp only [Nat.min_def]
  split <;> omega

theorem full_balance_has_no_excess (balance benefits : Nat)
    (covers : balance ≤ benefits) :
    protectedAmount balance benefits = balance ∧ excess balance benefits = 0 := by
  simp [protectedAmount, excess, Nat.min_eq_left covers]

/-- The same account balance is compatible with different protected
amounts and notice outcomes when qualifying deposits differ. -/
theorem equal_balance_different_access :
    protectedAmount 5000 4500 = 4500 ∧
    protectedAmount 5000 5000 = 5000 ∧
    accountNotice 5000 4500 ∧ ¬ accountNotice 5000 5000 := by
  unfold accountNotice
  decide

end ProtectedBalance
