import Std

/-! One close of a hypothetical standing and discretionary payment ledger. -/
namespace SplitCustodyPayments

inductive Policy where
  | custodianAll
  | jointAll
  | continuityJoint
  deriving DecidableEq

structure Close where
  office : Option Nat
  custody : Option Nat
  requester : Nat
  standingDue : Nat
  discretionaryRequest : Nat
  standingChannelLive : Bool

def custodian (c : Close) : Bool := c.custody == some c.requester
def joint (c : Close) : Bool := c.office == some c.requester && custodian c

def discretionaryAllowed (p : Policy) (c : Close) : Bool :=
  match p with
  | .custodianAll => custodian c
  | .jointAll | .continuityJoint => joint c

def standingAllowed (p : Policy) (c : Close) : Bool :=
  discretionaryAllowed p c || (decide (p = .continuityJoint) && c.standingChannelLive)

def pay (allowed : Bool) (amount balance : Nat) : Nat :=
  if allowed = true ∧ amount ≤ balance then amount else 0

def standingPaid (p : Policy) (balance : Nat) (c : Close) : Nat :=
  pay (standingAllowed p c) c.standingDue balance

def discretionaryPaid (p : Policy) (balance : Nat) (c : Close) : Nat :=
  pay (discretionaryAllowed p c) c.discretionaryRequest (balance - standingPaid p balance c)

def closing (p : Policy) (balance : Nat) (c : Close) : Nat :=
  balance - standingPaid p balance c - discretionaryPaid p balance c

theorem joint_requires_both (c : Close) :
    joint c = true ↔ c.office = some c.requester ∧ c.custody = some c.requester := by
  simp [joint, custodian]

theorem pay_le_balance (allowed : Bool) (amount balance : Nat) :
    pay allowed amount balance ≤ balance := by
  unfold pay
  split <;> omega

theorem settlement_conserves_balance (p : Policy) (balance : Nat) (c : Close) :
    closing p balance c + standingPaid p balance c + discretionaryPaid p balance c = balance := by
  have hs : standingPaid p balance c ≤ balance := pay_le_balance _ _ _
  have hd : discretionaryPaid p balance c ≤ balance - standingPaid p balance c := pay_le_balance _ _ _
  unfold closing
  omega

theorem split_blocks_discretion (c : Close) (balance : Nat) (h : c.office ≠ c.custody) :
    discretionaryPaid .continuityJoint balance c = 0 ∧ discretionaryPaid .jointAll balance c = 0 := by
  have hj : joint c = false := by
    cases he : joint c with
    | false => rfl
    | true =>
      have hb := (joint_requires_both c).mp he
      exact (h (hb.1.trans hb.2.symm)).elim
  simp [discretionaryPaid, discretionaryAllowed, pay, hj]

theorem live_standing_can_pay (c : Close) (balance : Nat)
    (live : c.standingChannelLive = true) (funded : c.standingDue ≤ balance) :
    standingPaid .continuityJoint balance c = c.standingDue := by
  simp [standingPaid, standingAllowed, pay, live, funded]

theorem outage_matches_joint_at_same_opening (c : Close) (balance : Nat)
    (off : c.standingChannelLive = false) :
    standingPaid .continuityJoint balance c = standingPaid .jointAll balance c ∧
    discretionaryPaid .continuityJoint balance c = discretionaryPaid .jointAll balance c ∧
    closing .continuityJoint balance c = closing .jointAll balance c := by
  simp [closing, discretionaryPaid, standingPaid, standingAllowed, discretionaryAllowed, off]

end SplitCustodyPayments
