import AppointmentObservation

open AppointmentObservation

-- Day ordinals relative to 2024-12-26; calendar conversion is outside Lean.
example :
    asOf 0 63 103 104 63 = .findingWithoutAppointment ∧
    asOf 0 63 103 104 102 = .findingWithoutAppointment ∧
    asOf 0 63 103 104 103 = .appointmentRecorded ∧
    asOf 0 63 103 104 104 = .takingOfficeRecorded := by decide

example : (88 - 63 : Nat) = 25 ∧ (103 - 88 : Nat) = 15 ∧
    (103 - 63 : Nat) = 40 ∧ (104 - 63 : Nat) = 41 := by decide

example : ordinaryMajority 300 = 151 ∧ twoThirds 300 = 200 ∧
    ordinaryMajority 300 ≤ 192 ∧ ¬ twoThirds 300 ≤ 192 := by decide
