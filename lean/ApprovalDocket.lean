import Std

/-! Recorded approval and listed amount for a fixed historical docket. -/
namespace ApprovalDocket

structure Row where
  listedCents : Nat
  recordedVote : Option Nat

def approvedBy (cutoff : Nat) (r : Row) : Bool :=
  match r.recordedVote with
  | none => false
  | some t => decide (t ≤ cutoff)

def approvedAmount (cutoff : Nat) (r : Row) : Nat :=
  if approvedBy cutoff r then r.listedCents else 0

def otherAmount (cutoff : Nat) (r : Row) : Nat :=
  if approvedBy cutoff r then 0 else r.listedCents

def total (f : Row → Nat) (rows : List Row) : Nat := (rows.map f).sum

theorem approval_requires_dated_vote (cutoff : Nat) (r : Row) :
    approvedBy cutoff r = true ↔ ∃ v, r.recordedVote = some v ∧ v ≤ cutoff := by
  cases h : r.recordedVote <;> simp [approvedBy, h]

theorem amount_partitions (cutoff : Nat) (rows : List Row) :
    total (approvedAmount cutoff) rows + total (otherAmount cutoff) rows =
      total Row.listedCents rows := by
  induction rows with
  | nil => simp [total]
  | cons r rs ih =>
    simp only [total, List.map_cons, List.sum_cons] at ih ⊢
    cases h : approvedBy cutoff r <;> simp [approvedAmount, otherAmount, h] <;> omega

theorem later_cutoff_does_not_reduce_approved_amount (early late : Nat)
    (hl : early ≤ late) (r : Row) :
    approvedAmount early r ≤ approvedAmount late r := by
  cases h : approvedBy early r
  · simp [approvedAmount, h]
  · obtain ⟨v, hv, he⟩ := (approval_requires_dated_vote early r).mp h
    have ht := (approval_requires_dated_vote late r).mpr ⟨v, hv, Nat.le_trans he hl⟩
    simp [approvedAmount, h, ht]

theorem future_vote_not_counted (cutoff vote : Nat) (r : Row)
    (h : r.recordedVote = some vote) (future : cutoff < vote) :
    approvedAmount cutoff r = 0 := by
  have hn : ¬ vote ≤ cutoff := by omega
  simp [approvedAmount, approvedBy, h, hn]

end ApprovalDocket
