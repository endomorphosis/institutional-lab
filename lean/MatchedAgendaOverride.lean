import Std

/-! Exact stage model for a single synthetic proposal with five ballot positions.
The clocks are premises of the assay, not estimated institutional timelines. -/
namespace MatchedAgendaOverride

inductive Arm where
  | central | executable | nominal
  deriving DecidableEq

def qualification (arm : Arm) (yes : Nat) : Option Nat :=
  match arm with
  | .central => none
  | _ => if 3 ≤ yes then some 1 else none

def agenda (arm : Arm) (yes : Nat) : Option Nat :=
  match arm with
  | .central => some 1
  | .executable => (qualification .executable yes).map (fun _ => 3)
  | .nominal => none

def vote (arm : Arm) (yes : Nat) : Option Nat :=
  (agenda arm yes).map (· + 1)

def passage (arm : Arm) (yes : Nat) : Option Nat :=
  if 3 ≤ yes then vote arm yes else none

def service (arm : Arm) (yes : Nat) (ready : Bool) : Option Nat :=
  if ready then (passage arm yes).map (· + 1) else none

def byDeadline (event : Option Nat) (deadline : Nat) : Prop :=
  ∃ day, event = some day ∧ day ≤ deadline

def beforeDeadline (event : Option Nat) (deadline : Nat) : Prop :=
  ∃ day, event = some day ∧ day < deadline

theorem nominal_has_no_vote (yes : Nat) :
    vote .nominal yes = none := rfl

theorem nominal_can_qualify_without_passage (yes : Nat) (majority : 3 ≤ yes) :
    qualification .nominal yes = some 1 ∧ passage .nominal yes = none := by
  simp [qualification, passage, majority, nominal_has_no_vote]

theorem passage_needs_majority (arm : Arm) (yes : Nat) (day : Nat)
    (passed : passage arm yes = some day) : 3 ≤ yes := by
  by_cases h : 3 ≤ yes
  · exact h
  · simp [passage, h] at passed

theorem no_service_without_readiness (arm : Arm) (yes : Nat) :
    service arm yes false = none := rfl

theorem service_follows_passage (arm : Arm) (yes day : Nat) (ready : Bool)
    (delivered : service arm yes ready = some day) :
    ready = true ∧ ∃ voteDay, passage arm yes = some voteDay ∧ day = voteDay + 1 := by
  cases ready
  · simp [service] at delivered
  · cases h : passage arm yes with
    | none => simp [service, h] at delivered
    | some prior =>
      simp [service, h] at delivered
      exact ⟨rfl, prior, rfl, delivered.symm⟩

theorem matched_majority_clocks (yes : Nat) (majority : 3 ≤ yes) :
    passage .central yes = some 2 ∧ service .central yes true = some 3 ∧
    passage .executable yes = some 4 ∧ service .executable yes true = some 5 := by
  simp [service, passage, vote, agenda, qualification, majority]

theorem inclusive_boundary (eventDay : Nat) :
    byDeadline (some eventDay) eventDay ∧ ¬ beforeDeadline (some eventDay) eventDay := by
  constructor
  · exact ⟨eventDay, rfl, Nat.le_refl _⟩
  · rintro ⟨day, same, earlier⟩
    cases same
    exact Nat.lt_irrefl _ earlier

theorem day_four_passage_without_service (yes : Nat) (majority : 3 ≤ yes) :
    byDeadline (passage .executable yes) 4 ∧
    ¬ byDeadline (service .executable yes true) 4 := by
  obtain ⟨_, _, hpass, hservice⟩ := matched_majority_clocks yes majority
  simp [byDeadline, hpass, hservice]

end MatchedAgendaOverride
