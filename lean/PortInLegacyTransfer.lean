import Std

namespace PortInLegacyTransfer

def gap (due opening current recovered : Nat) : Nat := due - (opening + current + recovered)
def requiredLegacy (due opening current : Nat) : Nat := due - (opening + current)
def outstanding (debt recovered : Nat) : Nat := debt - recovered
def usable (amount day cutoff : Nat) : Nat := if day ≤ cutoff then amount else 0

/-- Only realized, usable cash can close the gap in this ledger. -/
theorem gap_by_recovery (due opening current recovered : Nat) :
    gap due opening current recovered = requiredLegacy due opening current - recovered := by
  simp only [gap, requiredLegacy]
  omega

theorem closes_iff (due opening current recovered : Nat) :
    gap due opening current recovered = 0 ↔ requiredLegacy due opening current ≤ recovered := by
  rw [gap_by_recovery]
  omega

theorem uncloseable_if_claim_too_small (due opening current debt recovered : Nat)
    (hcap : recovered ≤ debt) (hshort : debt < requiredLegacy due opening current) :
    0 < gap due opening current recovered := by
  rw [gap_by_recovery]
  omega

theorem outstanding_conserved (debt recovered : Nat) (h : recovered ≤ debt) :
    outstanding debt recovered + recovered = debt := by
  simp only [outstanding]
  omega

theorem later_receipt_not_usable (amount day cutoff : Nat) (h : cutoff < day) :
    usable amount day cutoff = 0 := by
  simp [usable, Nat.not_le.mpr h]

theorem same_review_different_due_gap :
    gap 10000 0 8000 (usable 2000 10 10) = 0 ∧
    gap 10000 0 8000 (usable 2000 11 10) = 2000 ∧
    outstanding 6000 (usable 2000 10 20) = 4000 ∧
    outstanding 6000 (usable 2000 11 20) = 4000 := by decide

end PortInLegacyTransfer
