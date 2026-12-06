import Std

/-! Arithmetic of an authorized cash rail trying whole pending claims once in
a supplied order. Authority and the order are inputs. These lemmas do not
verify the Python model, real payments, or any government comparison. -/
namespace CustodyArrears

structure Claim where
  due : Nat
  wait : Nat
  amount : Nat
  deriving DecidableEq

def deadline (c : Claim) : Nat := c.due + c.wait

def active (tick : Nat) (c : Claim) : Bool := decide (tick ≤ deadline c)

def onTime (tick : Nat) (c : Claim) : Bool := decide (tick = c.due)

def late (tick : Nat) (c : Claim) : Bool :=
  decide (c.due < tick ∧ tick ≤ deadline c)

def total : List Claim → Nat
  | [] => 0
  | c :: cs => c.amount + total cs

structure Clearing where
  balance : Nat
  paid : List Claim
  pending : List Claim

/-- Individually unaffordable claims remain, but do not block later claims. -/
def tryClaims (balance : Nat) : List Claim → Clearing
  | [] => ⟨balance, [], []⟩
  | c :: cs =>
    if c.amount ≤ balance then
      let r := tryClaims (balance - c.amount) cs
      ⟨r.balance, c :: r.paid, r.pending⟩
    else
      let r := tryClaims balance cs
      ⟨r.balance, r.paid, c :: r.pending⟩

def settle (allowed : Bool) (balance : Nat) (cs : List Claim) : Clearing :=
  if allowed then tryClaims balance cs else ⟨balance, [], cs⟩

/-- Boundary is inclusive, but surviving the boundary is not being on time. -/
theorem deadline_and_late (c : Claim) (tick : Nat) :
    active (deadline c) c = true ∧ active (deadline c + 1) c = false ∧
    (late tick c = true → onTime tick c = false) := by
  simp [active, late, onTime]
  omega

theorem try_claims_conservation (balance : Nat) (cs : List Claim) :
    (tryClaims balance cs).balance + total (tryClaims balance cs).paid = balance ∧
    total (tryClaims balance cs).paid + total (tryClaims balance cs).pending = total cs := by
  induction cs generalizing balance with
  | nil => simp [tryClaims, total]
  | cons c cs ih =>
    by_cases h : c.amount ≤ balance
    · obtain ⟨hc, hd⟩ := ih (balance - c.amount)
      simp [tryClaims, h, total]
      omega
    · obtain ⟨hc, hd⟩ := ih balance
      simp [tryClaims, h, total]
      omega

theorem expiry_partition (tick : Nat) (cs : List Claim) :
    total (cs.filter (active tick)) + total (cs.filter (fun c => !active tick c)) = total cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    cases h : active tick c <;> simp [h, total] <;> omega

structure Close where
  balance : Nat
  paid : List Claim
  pending : List Claim
  expired : List Claim
  discretionary : Nat

/-- The order of prior and posted claims is supplied by policy. Discretion
follows standing clearance and never becomes a standing claim. -/
def close (tick opening topUp request : Nat) (standingAllowed discretionaryAllowed : Bool)
    (ordered : List Claim) : Close :=
  let r := settle standingAllowed (opening + topUp) (ordered.filter (active tick))
  let d := if discretionaryAllowed = true ∧ request ≤ r.balance then request else 0
  ⟨r.balance - d, r.paid, r.pending, ordered.filter (fun c => !active tick c), d⟩

/-- Per-close invariant for the supplied ordered ledger, including expiries,
actual standing payments, last-observed pending claims and discretionary cash. -/
theorem close_conservation (tick opening topUp request : Nat)
    (standingAllowed discretionaryAllowed : Bool) (ordered : List Claim) :
    let r := close tick opening topUp request standingAllowed discretionaryAllowed ordered
    r.balance + total r.paid + r.discretionary = opening + topUp ∧
    total r.paid + total r.pending + total r.expired = total ordered := by
  let activeClaims := ordered.filter (active tick)
  let r := settle standingAllowed (opening + topUp) activeClaims
  have hs : r.balance + total r.paid = opening + topUp ∧
      total r.paid + total r.pending = total activeClaims := by
    cases standingAllowed with
    | false => simp [r, settle, total]
    | true => exact try_claims_conservation _ _
  have he := expiry_partition tick ordered
  change r.balance - (if discretionaryAllowed = true ∧ request ≤ r.balance then request else 0)
      + total r.paid + (if discretionaryAllowed = true ∧ request ≤ r.balance then request else 0)
      = opening + topUp ∧
      total r.paid + total r.pending + total (ordered.filter (fun c => !active tick c)) =
        total ordered
  have hc : total activeClaims = total (ordered.filter (active tick)) := rfl
  split <;> omega

def dueTwo : Claim := ⟨2, 1, 2⟩
def dueThree : Claim := ⟨3, 1, 2⟩

/-- Same close-three cash and total paid; only oldest-first preserves a
recoverable close-four claim after the common top-up. -/
theorem scarce_priority_witness :
    let old := close 3 3 0 0 true true [dueTwo, dueThree]
    let new := close 3 3 0 0 true true [dueThree, dueTwo]
    let oldNext := close 4 old.balance 2 0 true true old.pending
    let newNext := close 4 new.balance 2 0 true true new.pending
    old.balance = new.balance ∧ total old.paid = total new.paid ∧
    old.paid = [dueTwo] ∧ new.paid = [dueThree] ∧
    late 3 dueTwo = true ∧ onTime 3 dueThree = true ∧
    oldNext.paid = [dueThree] ∧ newNext.paid = [] ∧
    oldNext.expired = [] ∧ newNext.expired = [dueTwo] := by
  decide

theorem an_unaffordable_head_does_not_block :
    let expensive : Claim := ⟨2, 1, 4⟩
    let r := close 3 3 0 0 true true [expensive, dueThree]
    r.paid = [dueThree] ∧ r.pending = [expensive] ∧ r.balance = 1 := by
  decide

end CustodyArrears
