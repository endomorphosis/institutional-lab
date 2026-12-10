import MatchedAgendaOverride

/-! Appointment eligibility is not service. The structural theorem preserves
the exact same dated assignment and capacity when eligibility weakly expands. -/
namespace AgendaServiceCapacity

abbrev Resident := Fin 3
abbrev Plan := Resident → Option Nat

def inWindow (openDay : Option Nat) (deadline day : Nat) : Prop :=
  ∃ first, openDay = some first ∧ first ≤ day ∧ day ≤ deadline

def weaklyEarlier (early late : Plan) : Prop :=
  ∀ i prior, late i = some prior → ∃ first, early i = some first ∧ first ≤ prior

def occupancy (plan : Plan) (day : Nat) : Nat :=
  ([0, 1, 2].filter (fun i : Resident => plan i == some day)).length

def countCompleted (plan : Plan) : Nat :=
  ([0, 1, 2].filter (fun i : Resident => (plan i).isSome)).length

def feasible (opens : Plan) (deadlines capacity : Nat → Nat) (plan : Plan) : Prop :=
  (∀ i day, plan i = some day → inWindow (opens i) (deadlines i.val) day) ∧
  ∀ day, occupancy plan day ≤ capacity day

theorem earlier_preserves_feasible (early late : Plan) (deadlines capacity : Nat → Nat)
    (plan : Plan) (earlier : weaklyEarlier early late)
    (h : feasible late deadlines capacity plan) :
    feasible early deadlines capacity plan := by
  refine ⟨?_, h.2⟩
  intro i day booked
  obtain ⟨prior, oldOpen, arrived, timely⟩ := h.1 i day booked
  obtain ⟨first, newOpen, earlierDay⟩ := earlier i prior oldOpen
  exact ⟨first, newOpen, Nat.le_trans earlierDay arrived, timely⟩

theorem earlier_preserves_attainable_count
    (early late : Plan) (deadlines capacity : Nat → Nat) (target : Nat)
    (earlier : weaklyEarlier early late)
    (h : ∃ plan, feasible late deadlines capacity plan ∧ countCompleted plan = target) :
    ∃ plan, feasible early deadlines capacity plan ∧ countCompleted plan = target := by
  obtain ⟨plan, valid, sameCount⟩ := h
  exact ⟨plan, earlier_preserves_feasible early late deadlines capacity plan earlier valid, sameCount⟩

def readyDate (arm : MatchedAgendaOverride.Arm) (yes : Nat) (ready : Bool) (i : Resident) :
    Option Nat :=
  if i = 0 then MatchedAgendaOverride.service arm yes ready
  else if i = 1 then some 3 else some 5

theorem central_weakly_earlier (yes : Nat) (majority : 3 ≤ yes) :
    weaklyEarlier (readyDate .central yes true) (readyDate .executable yes true) := by
  obtain ⟨_, central, _, bypass⟩ := MatchedAgendaOverride.matched_majority_clocks yes majority
  intro i prior priorDate
  by_cases a : i = 0
  · have eq : 5 = prior := by simpa [readyDate, a, bypass] using priorDate
    exact ⟨3, by simp [readyDate, a, central], by rw [← eq]; decide⟩
  · exact ⟨prior, by simpa [readyDate, a] using priorDate, Nat.le_refl _⟩

-- A-first and unit day capacity only. General earliest-deadline policy
-- and corner-case enumeration are not part of this Lean witness.
abbrev Booking := List (Resident × Nat)

def standingStep (opens : Plan) (aDeadline bDeadline day : Nat) (booked : Booking) :
    Booking :=
  let order : List (Resident × Nat) := [(0, aDeadline), (1, bDeadline), (2, 6)]
  let next := order.find? (fun (i, expires) =>
    !(booked.any (fun entry => entry.1 == i)) &&
      (opens i).any (fun first => first ≤ day && day ≤ expires))
  match next with
  | none => booked
  | some (i, _) => booked ++ [(i, day)]

def standingUnit (arm : MatchedAgendaOverride.Arm) (aDeadline bDeadline : Nat) : Booking :=
  [3, 5, 6].foldl (fun booked day =>
    standingStep (readyDate arm 3 true) aDeadline bDeadline day booked) []

theorem central_faster_but_fewer :
    standingUnit .central 5 4 = [(0, 3), (2, 5)] ∧
    standingUnit .executable 5 4 = [(1, 3), (0, 5), (2, 6)] := by decide

theorem equally_many_different_people :
    standingUnit .central 4 4 = [(0, 3), (2, 5)] ∧
    standingUnit .executable 4 4 = [(1, 3), (2, 5)] := by decide

theorem central_faster_and_more :
    standingUnit .central 4 5 = [(0, 3), (1, 5), (2, 6)] ∧
    standingUnit .executable 4 5 = [(1, 3), (2, 5)] := by decide

end AgendaServiceCapacity
