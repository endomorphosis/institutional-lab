import Std

/-! Partial-identification arithmetic for a stipulated disjoint list of
weighted units. Timeliness status is input. The same completion selects
an unknown row for both counts and balances. No FDIC rule, source facts,
aggregation feasibility for arbitrary interior pairs, or receipts are proved. -/
namespace FdicAccessCoverage

inductive Status where
  | timely | late | unknown
  deriving DecidableEq

structure Row where
  status : Status
  people : Nat
  balance : Nat

def includes (status : Status) (completion : Bool) : Bool :=
  match status with
  | .timely => true
  | .late => false
  | .unknown => completion

def lower (weight : Row → Nat) : List Row → Nat
  | [] => 0
  | row :: rest => (if row.status = .timely then weight row else 0) + lower weight rest

def unknownMass (weight : Row → Nat) : List Row → Nat
  | [] => 0
  | row :: rest => (if row.status = .unknown then weight row else 0) + unknownMass weight rest

def upper (weight : Row → Nat) (rows : List Row) : Nat :=
  lower weight rows + unknownMass weight rows

/-- An independent Boolean for each indexed row; known rows ignore it. -/
def availableBy (weight : Row → Nat) (complete : Nat → Bool) : Nat → List Row → Nat
  | _, [] => 0
  | index, row :: rest =>
      (if includes row.status (complete index) then weight row else 0) +
        availableBy weight complete (index + 1) rest

theorem verified_ignores_choice (status : Status) (known : status ≠ .unknown)
    (a b : Bool) : includes status a = includes status b := by
  cases status <;> simp_all [includes]

/-- A Boolean unknown completion at a single deadline can be represented
by clearance on that day or its successor. This is a witness, not a date
assignment to any observed ledger row. -/
theorem deadline_witness (due : Nat) (choice : Bool) :
    (if choice then due else due + 1) ≤ due ↔ choice = true := by
  cases choice <;> simp

theorem completion_bounded (weight : Row → Nat) (complete : Nat → Bool)
    (index : Nat) (rows : List Row) :
    lower weight rows ≤ availableBy weight complete index rows ∧
      availableBy weight complete index rows ≤ upper weight rows := by
  induction rows generalizing index with
  | nil => simp [lower, upper, unknownMass, availableBy]
  | cons row rest ih =>
    have constraints := ih (index + 1)
    obtain ⟨status, people, balance⟩ := row
    cases status <;> cases choose : complete index <;>
      simp [lower, upper, unknownMass, availableBy, includes, choose] at * <;> omega

theorem all_late_lower (weight : Row → Nat) (index : Nat) (rows : List Row) :
    availableBy weight (fun _ => false) index rows = lower weight rows := by
  induction rows generalizing index with
  | nil => rfl
  | cons row rest ih =>
    obtain ⟨status, people, balance⟩ := row
    cases status <;> simp [availableBy, includes, lower, ih]

theorem all_timely_upper (weight : Row → Nat) (index : Nat) (rows : List Row) :
    availableBy weight (fun _ => true) index rows = upper weight rows := by
  induction rows generalizing index with
  | nil => rfl
  | cons row rest ih =>
    obtain ⟨status, people, balance⟩ := row
    cases status <;> simp [availableBy, includes, lower, upper, unknownMass, ih] <;> omega

/-- This establishes simultaneous attainability at the two aligned extrema,
not a rectangle of feasible interior (count, balance) combinations. -/
theorem sharp_aligned (rows : List Row) :
    (∃ completion : Nat → Bool,
      availableBy Row.people completion 0 rows = lower Row.people rows ∧
      availableBy Row.balance completion 0 rows = lower Row.balance rows) ∧
    (∃ completion : Nat → Bool,
      availableBy Row.people completion 0 rows = upper Row.people rows ∧
      availableBy Row.balance completion 0 rows = upper Row.balance rows) :=
  ⟨⟨fun _ => false, all_late_lower _ _ _, all_late_lower _ _ _⟩,
   ⟨fun _ => true, all_timely_upper _ _ _, all_timely_upper _ _ _⟩⟩

/-- Synthetic fixture; the 100 verified timely people share a grouped row.
Each unknown person is a separate row with its own completion bit. -/
def fixture : List Row :=
  [⟨.timely, 100, 10000⟩, ⟨.unknown, 1, 2000⟩, ⟨.unknown, 1, 3000⟩,
   ⟨.unknown, 1, 5000⟩, ⟨.unknown, 1, 20000⟩, ⟨.late, 1, 10000⟩]

theorem fixture_bounds :
    (fixture.map Row.people).sum = 105 ∧ (fixture.map Row.balance).sum = 50000 ∧
    lower Row.people fixture = 100 ∧ upper Row.people fixture = 104 ∧
    lower Row.balance fixture = 10000 ∧ upper Row.balance fixture = 40000 := by decide

/-- Two completions of the same fixture. More timely people can coincide
with a smaller timely balance. Each completion is shared across measures. -/
theorem fixture_interior :
    availableBy Row.people (fun i => decide (1 ≤ i ∧ i ≤ 3)) 0 fixture = 103 ∧
    availableBy Row.balance (fun i => decide (1 ≤ i ∧ i ≤ 3)) 0 fixture = 20000 ∧
    availableBy Row.people (fun i => i == 4) 0 fixture = 101 ∧
    availableBy Row.balance (fun i => i == 4) 0 fixture = 30000 := by decide

end FdicAccessCoverage
