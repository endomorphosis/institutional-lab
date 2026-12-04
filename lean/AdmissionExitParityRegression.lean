import AdmissionExitParity

open SharedCapacityExit

example : capacityExit 10 12 10 13 - capacityExit 9 11 9 13 = -1 := by decide
