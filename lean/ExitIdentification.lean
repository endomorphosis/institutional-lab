import SignedExitLoss

/-! A two-world identification witness. Observed policy is externally assigned
restraint. The only hidden coordinate is an extraction-branch admission slot. -/
namespace ExitIdentification

inductive Policy where
  | restraint | extraction
  deriving DecidableEq, Repr

inductive Residence where
  | origin | destination
  deriving DecidableEq, Repr

structure MonthRow where
  person : Nat
  month : Nat
  residence : Residence
  mover : Option Nat
  deriving DecidableEq, Repr

structure World where
  extractionSlot : Bool
  deriving DecidableEq, Repr

def leaves (w : World) (p : Policy) : Bool :=
  match p with
  | .restraint => false
  | .extraction => w.extractionSlot

def residence (w : World) (p : Policy) (person month : Nat) : Residence :=
  if person = 0 then
    if 2 ≤ month ∧ month < 7 then .destination else .origin
  else
    if leaves w p = true ∧ month = 12 then .destination else .origin

def row (w : World) (p : Policy) (person month : Nat) : MonthRow :=
  let r := residence w p person month
  let flag := if month = 1 then none
    else some (if r = residence w p person (month - 1) then 1 else 3)
  ⟨person, month, r, flag⟩

def history (w : World) (p : Policy) : List MonthRow :=
  [0, 1].flatMap (fun person => (List.range 12).map fun i => row w p person (i+1))

def observe (w : World) : Policy × List MonthRow :=
  (.restraint, history w .restraint)

def disciplined (w : World) (baseline gain contribution : Int) : Prop :=
  SignedExitLoss.extractReturn baseline gain (fun _ => leaves w .extraction)
    [⟨contribution⟩] ≤ baseline

theorem same_realized_history (a b : World) : observe a = observe b := by
  cases a with
  | mk a =>
    cases b with
    | mk b =>
      cases a <;> cases b <;> rfl

theorem different_counterfactual_departures :
    leaves ⟨false⟩ .extraction = false ∧ leaves ⟨true⟩ .extraction = true ∧
    row ⟨false⟩ .extraction 1 12 ≠ row ⟨true⟩ .extraction 1 12 := by
  decide

theorem no_feasible_exit_identifier :
    ¬ ∃ identify : Policy × List MonthRow → Bool,
      ∀ w : World, identify (observe w) = leaves w .extraction := by
  intro h
  obtain ⟨identify, correct⟩ := h
  have yes := correct ⟨true⟩
  have no := correct ⟨false⟩
  rw [same_realized_history ⟨true⟩ ⟨false⟩, no] at yes
  contradiction

theorem opposite_strict_returns (baseline gain contribution : Int)
    (positive : 0 < gain) (enough : gain < contribution) :
    baseline < SignedExitLoss.extractReturn baseline gain (fun _ => leaves ⟨false⟩ .extraction)
      [⟨contribution⟩] ∧
    SignedExitLoss.extractReturn baseline gain (fun _ => leaves ⟨true⟩ .extraction)
      [⟨contribution⟩] < baseline := by
  simp [SignedExitLoss.extractReturn, SignedExitLoss.loss, leaves]
  omega

theorem no_history_identifier (baseline gain contribution : Int)
    (positive : 0 < gain) (enough : gain < contribution) :
    ¬ ∃ identify : Policy × List MonthRow → Bool,
      ∀ w : World, identify (observe w) = true ↔ disciplined w baseline gain contribution := by
  intro h
  obtain ⟨identify, correct⟩ := h
  have returns := opposite_strict_returns baseline gain contribution positive enough
  have yes : disciplined ⟨true⟩ baseline gain contribution := Int.le_of_lt returns.2
  have no : ¬ disciplined ⟨false⟩ baseline gain contribution := Int.not_le_of_gt returns.1
  have answer := (correct ⟨true⟩).mpr yes
  rw [same_realized_history ⟨true⟩ ⟨false⟩] at answer
  exact no ((correct ⟨false⟩).mp answer)

end ExitIdentification
