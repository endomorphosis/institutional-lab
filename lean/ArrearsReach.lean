import Std

/-! Bounds for a closed synthetic ledger with equal opening debts.
Program-level reporting alone need not satisfy these extra conditions. -/
namespace ArrearsReach

def dollars : List Nat → Nat
  | [] => 0
  | p :: ps => p + dollars ps

def touched : List Nat → Nat
  | [] => 0
  | p :: ps => (if 0 < p then 1 else 0) + touched ps

def settled (balance : Nat) : List Nat → Nat
  | [] => 0
  | p :: ps => (if balance ≤ p then 1 else 0) + settled balance ps

def unpaid (balance : Nat) : List Nat → Nat
  | [] => 0
  | p :: ps => (balance - p) + unpaid balance ps

theorem full_cash_floor (balance : Nat) (rows : List Nat) :
    settled balance rows * balance ≤ dollars rows := by
  induction rows with
  | nil => simp [settled, dollars]
  | cons p ps ih =>
    by_cases h : balance ≤ p
    · simp only [settled, if_pos h, dollars, Nat.add_mul, Nat.one_mul]
      omega
    · simp only [settled, if_neg h, dollars, Nat.zero_add]
      omega

/-- If no case can overpay its equal opening balance, the fixed-cohort
arrears stock and cumulative cash add back to the opening principal. -/
theorem matched_closed_ledger (balance : Nat) (rows : List Nat)
    (cap : ∀ p ∈ rows, p ≤ balance) :
    unpaid balance rows + dollars rows = rows.length * balance := by
  induction rows with
  | nil => simp [unpaid, dollars]
  | cons p ps ih =>
    have hp := cap p (by simp)
    have ht := ih (fun q hq => cap q (by simp [hq]))
    simp only [unpaid, dollars, List.length_cons, Nat.add_mul, Nat.one_mul]
    omega

/-- Even in a fixed cohort, the count making any payment, cash paid, and
remaining end stock do not identify how many cases paid in full. -/
theorem same_aggregate_different_settlement :
    ∃ a b : List Nat,
      a.length = 3 ∧ b.length = 3 ∧
      (∀ p ∈ a, p ≤ 100) ∧ (∀ p ∈ b, p ≤ 100) ∧
      touched a = 2 ∧ touched b = 2 ∧
      dollars a = 101 ∧ dollars b = 101 ∧
      unpaid 100 a = 199 ∧ unpaid 100 b = 199 ∧
      settled 100 a = 1 ∧ settled 100 b = 0 := by
  refine ⟨[100, 1, 0], [50, 51, 0], ?_⟩
  simp [touched, dollars, unpaid, settled]

end ArrearsReach
