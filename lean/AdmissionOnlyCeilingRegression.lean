import AdmissionOnlyCeiling

open AdmissionOnlyCeiling

example : ¬ fits 10 1 16 10 := by unfold fits; decide
example : fits 10 1 16 11 := by unfold fits; decide
example : ¬ fits 10 1 10 16 := by unfold fits; decide
example : ¬ fits 0 2 16 1 := by unfold fits; decide
