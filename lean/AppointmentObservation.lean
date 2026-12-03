import Std

/-! Date-order and count arithmetic for separately supplied observation
milestones. The inputs do not establish legal effect or causal attribution. -/
namespace AppointmentObservation

inductive Stage where
  | notYetElected
  | electionRecorded
  | findingWithoutAppointment
  | appointmentRecorded
  | takingOfficeRecorded
  deriving DecidableEq, Repr

def asOf (election finding appointment entry day : Nat) : Stage :=
  if entry ≤ day then .takingOfficeRecorded
  else if appointment ≤ day then .appointmentRecorded
  else if finding ≤ day then .findingWithoutAppointment
  else if election ≤ day then .electionRecorded
  else .notYetElected

/-- The finding window does not advance the appointment or entry flags. -/
theorem finding_does_not_advance (e f a i day : Nat)
    (ordered : a ≤ i) (reached : f ≤ day) (before : day < a) :
    asOf e f a i day = .findingWithoutAppointment := by
  have noAppointment : ¬ a ≤ day := by omega
  have noEntry : ¬ i ≤ day := by omega
  simp [asOf, noEntry, noAppointment, reached]

theorem appointment_not_yet_entry (e f a i day : Nat)
    (reached : a ≤ day) (before : day < i) :
    asOf e f a i day = .appointmentRecorded := by
  have noEntry : ¬ i ≤ day := by omega
  simp [asOf, noEntry, reached]

/-- Splitting the elapsed interval at an intermediate observed boundary
accounts for time, but assigns no responsibility for it. -/
theorem elapsed_partition (finding handoff appointment : Nat)
    (h₁ : finding ≤ handoff) (h₂ : handoff ≤ appointment) :
    (handoff - finding) + (appointment - handoff) = appointment - finding := by
  omega

def ordinaryMajority (members : Nat) : Nat := members / 2 + 1

def twoThirds (members : Nat) : Nat := (2 * members + 2) / 3

theorem ordinary_threshold_spec (members yes : Nat) :
    ordinaryMajority members ≤ yes ↔ members < 2 * yes := by
  unfold ordinaryMajority
  omega

theorem two_thirds_threshold_spec (members yes : Nat) :
    twoThirds members ≤ yes ↔ 2 * members ≤ 3 * yes := by
  unfold twoThirds
  omega

end AppointmentObservation
