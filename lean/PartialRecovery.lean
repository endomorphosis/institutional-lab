import Std

namespace PartialRecovery

theorem partial_conserves_gross (gross recovered outstanding : Nat)
    (h : gross = recovered + outstanding) (hr : 0 < recovered) (ho : 0 < outstanding) :
    recovered < gross ∧ outstanding < gross := by omega

/-- A pair is (nonnegative dollar amount, nonnegative value weight in mills). -/
def amount : List (Nat × Nat) → Nat
  | [] => 0
  | a :: tail => a.1 + amount tail

def weighted : List (Nat × Nat) → Nat
  | [] => 0
  | a :: tail => a.1 * a.2 + weighted tail

theorem tranche_weight_bounds (tranches : List (Nat × Nat)) (lo hi : Nat)
    (h : ∀ a ∈ tranches, lo ≤ a.2 ∧ a.2 ≤ hi) :
    amount tranches * lo ≤ weighted tranches ∧ weighted tranches ≤ amount tranches * hi := by
  induction tranches with
  | nil => simp [amount, weighted]
  | cons a tail ih =>
    have ha := h a (by simp)
    have ht := ih (fun p hp => h p (by simp [hp]))
    have lower := Nat.mul_le_mul_left a.1 ha.1
    have upper := Nat.mul_le_mul_left a.1 ha.2
    simp only [amount, weighted, Nat.add_mul]
    omega

theorem endpoint_attained (a w : Nat) :
    amount [(a,w)] = a ∧ weighted [(a,w)] = a * w := by
  simp [amount, weighted]

end PartialRecovery
