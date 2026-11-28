import Std

namespace RestatementRecovery

structure CaseKey where
  issuer : Nat
  restatement : Int
  deriving DecidableEq

/-- Amounts are idealized whole dollars; positive amounts are stored minus one. -/
inductive Evidence where
  | pending (expectsZero : Bool)
  | noRecoveryRequired
  | quantified (amountMinusOne : Nat)
  | reportedFull (amountMinusOne : Nat)

def excess : Evidence → Option Nat
  | .pending _ => none
  | .noRecoveryRequired => some 0
  | .quantified n | .reportedFull n => some (n + 1)

def reportedRecovered : Evidence → Option Nat
  | .reportedFull n => some (n + 1)
  | _ => none

theorem reported_recovery_has_same_positive_excess
    {e : Evidence} {n : Nat} (h : reportedRecovered e = some n) :
    excess e = some n ∧ 0 < n := by
  cases e with
  | pending _ | noRecoveryRequired | quantified _ => simp [reportedRecovered] at h
  | reportedFull a =>
    cases h
    exact ⟨rfl, Nat.zero_lt_succ a⟩

structure Observation where
  key : CaseKey
  filingDay : Int
  evidence : Evidence

def eligible (key : CaseKey) (cutoff : Int) (o : Observation) : Bool :=
  decide (o.key = key ∧ o.filingDay ≤ cutoff)

def visible (key : CaseKey) (cutoff : Int) (rows : List Observation) :
    List Observation := rows.filter (eligible key cutoff)

theorem visible_evidence_is_local_and_public
    {key cutoff rows o} (h : o ∈ visible key cutoff rows) :
    o.key = key ∧ o.filingDay ≤ cutoff := by
  simpa [visible, eligible] using (List.mem_filter.mp h).2

theorem other_case_cannot_change_visible
    {key cutoff rows o} (h : o.key ≠ key) :
    visible key cutoff (o :: rows) = visible key cutoff rows := by
  simp [visible, eligible, h]

theorem later_filing_cannot_change_visible
    {key cutoff rows o} (h : cutoff < o.filingDay) :
    visible key cutoff (o :: rows) = visible key cutoff rows := by
  have hn : ¬ o.filingDay ≤ cutoff := Int.not_le.mpr h
  simp [visible, eligible, hn]

end RestatementRecovery
