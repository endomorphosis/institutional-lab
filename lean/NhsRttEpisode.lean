import Std

/-! Arithmetic for a narrow reporting-clock fixture; no causal or clinical claim. -/
namespace NhsRttEpisode

def reportedAge (t : Nat) (clockStart : Option Nat) : Option Nat :=
  clockStart.map fun s => t - s

def within18 (age : Option Nat) : Bool :=
  match age with
  | none => false
  | some d => d ≤ 126

theorem absent_reporting_period (t : Nat) :
    reportedAge t none = none ∧ within18 (reportedAge t none) = false := by simp [reportedAge, within18]

theorem restart_cannot_increase_reported_wait (r restart t : Nat) (h : r ≤ restart) :
    t - restart ≤ t - r := by omega

theorem exact_threshold_inclusive :
    within18 (some 126) = true ∧ within18 (some 127) = false := by decide

/-- At fixed nonzero denominator, converting precisely one older open
    period into a young open period strictly raises the measured share. -/
theorem one_reset_strictly_raises_share (timely total : Nat) (h : 0 < total) :
    timely * total < (timely + 1) * total := by
  rw [Nat.add_mul, Nat.one_mul]
  omega

/-- Comparing before and after dropping an old observation by cross
    multiplication. Use a ratio only if the new denominator is positive. -/
theorem removing_old_weakly_raises_share (timely remaining : Nat) :
    timely * remaining ≤ timely * (remaining + 1) := by
  rw [Nat.mul_add, Nat.mul_one]
  omega

theorem held_snapshot_ages :
    reportedAge 132 (some 0) = some 132 ∧ reportedAge 132 none = none ∧
    reportedAge 140 (some 0) = some 140 ∧ reportedAge 140 (some 135) = some 5 ∧
    reportedAge 140 (some 80) = some 60 := by decide

theorem held_treatment_clocks :
    (165 : Nat) - 0 = 165 ∧ (180 : Nat) - 0 = 180 ∧ (180 : Nat) - 135 = 45 := by decide

end NhsRttEpisode
