import Std

/-!
An upper-year constraint on restoring amounts from a fixed, already-suspended
ledger. Satisfying it does not supply a decision, an appropriation, or a payment.
-/
namespace CommitmentVintageCliff

structure Entry where
  vintage : Nat
  amount : Nat

def recoverable (year : Nat) : List Entry → Nat
  | [] => 0
  | r :: rs =>
      (if year ≤ r.vintage + 2 then r.amount else 0) + recoverable year rs

def atDeadline (year : Nat) : List Entry → Nat
  | [] => 0
  | r :: rs =>
      (if year = r.vintage + 2 then r.amount else 0) + atDeadline year rs

/-- In a fixed ledger, advancing the budget year by one removes exactly
    the entries whose last admissible year was the prior year. -/
theorem one_year_cliff (year : Nat) (entries : List Entry) :
    recoverable year entries = recoverable (year + 1) entries + atDeadline year entries := by
  induction entries with
  | nil => simp [recoverable, atDeadline]
  | cons r rs ih =>
    by_cases hnow : year ≤ r.vintage + 2
    · by_cases hnext : year + 1 ≤ r.vintage + 2
      · have he : year ≠ r.vintage + 2 := by omega
        simp only [recoverable, atDeadline, if_pos hnow, if_pos hnext, if_neg he, Nat.zero_add]
        omega
      · have he : year = r.vintage + 2 := by omega
        simp only [recoverable, atDeadline, if_pos hnow, if_neg hnext, if_pos he, Nat.zero_add]
        omega
    · have hnext : ¬ year + 1 ≤ r.vintage + 2 := by omega
      have he : year ≠ r.vintage + 2 := by omega
      simp only [recoverable, atDeadline, if_neg hnow, if_neg hnext, if_neg he, Nat.zero_add]
      exact ih

theorem no_later_reentry (r : Entry) (year : Nat)
    (h : r.vintage + 2 < year) :
    recoverable year [r] = 0 := by
  simp [recoverable, Nat.not_le.mpr h]

end CommitmentVintageCliff
