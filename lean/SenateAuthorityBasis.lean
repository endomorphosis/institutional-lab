import Std

/-! Local, day-resolution arithmetic of one occupied, fixed-actor seat
and at most one appointed-to-elected basis change. Dates and authority
classification are inputs. No historical, legal, causal, or vote claim
follows from this model. -/
namespace SenateAuthorityBasis

inductive Basis where
  | appointed | elected
  deriving DecidableEq

structure Window where
  first : Nat
  stop : Nat
  valid : first ≤ stop

structure Seat where
  window : Window
  actor : Nat
  switch : Option Nat

def occupied (seat : Seat) (day : Nat) : Bool :=
  decide (seat.window.first ≤ day ∧ day < seat.window.stop)

def observer (seat : Seat) (day : Nat) : Option Nat :=
  if occupied seat day then some seat.actor else none

def basisAt (seat : Seat) (day : Nat) : Option Basis :=
  if occupied seat day then
    match seat.switch with
      | none => some .appointed
      | some boundary => some (if day < boundary then .appointed else .elected)
  else none

def cut (w : Window) (switch : Option Nat) : Nat :=
  match switch with
    | none => w.stop
    | some boundary => min w.stop (max w.first boundary)

def exposure (w : Window) (switch : Option Nat) : Nat × Nat :=
  (cut w switch - w.first, w.stop - cut w switch)

theorem cut_bounds (w : Window) (s : Option Nat) :
    w.first ≤ cut w s ∧ cut w s ≤ w.stop := by
  have ordered := w.valid
  cases s <;> simp only [cut] <;> omega

/-- Gate intervals form a disjoint count partition on the held window. -/
theorem exposures_sum (w : Window) (s : Option Nat) :
    (exposure w s).1 + (exposure w s).2 = w.stop - w.first := by
  have bounds := cut_bounds w s
  unfold exposure
  omega

theorem distinct_gate_dates (seat : Seat) (day : Nat) (boundary : Nat)
    (switches : seat.switch = some boundary)
    (inside : seat.window.first ≤ day ∧ day < seat.window.stop) :
    (basisAt seat day = some .appointed ↔ day < boundary) ∧
    (basisAt seat day = some .elected ↔ boundary ≤ day) := by
  by_cases earlier : day < boundary
  · have late : ¬ boundary ≤ day := by omega
    simp [basisAt, occupied, inside, switches, earlier, late]
  · have late : boundary ≤ day := by omega
    simp [basisAt, occupied, inside, switches, earlier, late]

/-- Actor-only observations cannot reveal the authority basis. -/
theorem same_observer (w : Window) (actor : Nat) (s t : Option Nat) (day : Nat) :
    observer ⟨w, actor, s⟩ day = observer ⟨w, actor, t⟩ day := rfl

theorem basis_switch_same_actor (seat : Seat) (oldDay newDay boundary : Nat)
    (sw : seat.switch = some boundary)
    (oldIn : seat.window.first ≤ oldDay ∧ oldDay < seat.window.stop)
    (newIn : seat.window.first ≤ newDay ∧ newDay < seat.window.stop)
    (oldGate : oldDay < boundary) (newGate : boundary ≤ newDay) :
    observer seat oldDay = some seat.actor ∧ observer seat newDay = some seat.actor ∧
    basisAt seat oldDay = some .appointed ∧ basisAt seat newDay = some .elected := by
  refine ⟨?_, ?_, (distinct_gate_dates seat oldDay boundary sw oldIn).1.mpr oldGate,
    (distinct_gate_dates seat newDay boundary sw newIn).2.mpr newGate⟩
  · simp [observer, occupied, oldIn]
  · simp [observer, occupied, newIn]

/-- Delaying a proposed switch shifts basis exposure without changing
the underlying occupied-window duration, including after clipping. -/
theorem later_cut (w : Window) (earlier later : Nat) (ordered : earlier ≤ later) :
    (exposure w (some earlier)).1 ≤ (exposure w (some later)).1 ∧
    (exposure w (some later)).2 ≤ (exposure w (some earlier)).2 ∧
    (exposure w (some earlier)).1 + (exposure w (some earlier)).2 =
      (exposure w (some later)).1 + (exposure w (some later)).2 := by
  have increase : cut w (some earlier) ≤ cut w (some later) := by
    simp only [cut]
    omega
  have totals := (exposures_sum w (some earlier)).trans (exposures_sum w (some later)).symm
  exact ⟨by unfold exposure; omega, by unfold exposure; omega, totals⟩

/-- Stipulated offsets from Dec 9, with Jan 3 excluded. -/
def exampleWindow : Window := ⟨0, 25, by decide⟩

theorem example_exposures :
    exposure exampleWindow (some 10) = (10, 15) ∧
    exposure exampleWindow none = (25, 0) ∧
    exposure exampleWindow (some 0) = (0, 25) := by decide

theorem same_observation_different_basis :
    observer ⟨exampleWindow, 1, some 0⟩ 0 = some 1 ∧
    observer ⟨exampleWindow, 1, none⟩ 0 = some 1 ∧
    basisAt ⟨exampleWindow, 1, some 0⟩ 0 = some .elected ∧
    basisAt ⟨exampleWindow, 1, none⟩ 0 = some .appointed := by decide

end SenateAuthorityBasis
