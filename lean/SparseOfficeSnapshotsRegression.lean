import SparseOfficeSnapshots
open SparseOfficeSnapshots
example : endCount (some 1) [some 2, some 1] = 2 := by decide
example : endHere (some 1) (finish (some 1) [some 2, some 1]) = 0 := by decide
example : endCount (none : Option Nat) [some 1, none] = 1 := by decide

-- One intermediate officeholder is lost and one temporary replacement returns.
example : calendarCounts
    [(some 1, [some 2, some 3]), (some 4, [some 5, some 4])] = (1, 4) := by decide

-- The same half-end correction helps in one block and hurts in the other.
example : scaledCalibrationGain 2 1 [0, 1] = 2 := by decide
example : scaledCalibrationGain 2 1 [0, 0] = -2 := by decide
