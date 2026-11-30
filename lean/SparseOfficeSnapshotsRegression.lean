import SparseOfficeSnapshots
open SparseOfficeSnapshots
example : endCount (some 1) [some 2, some 1] = 2 := by decide
example : endHere (some 1) (finish (some 1) [some 2, some 1]) = 0 := by decide
example : endCount (none : Option Nat) [some 1, none] = 1 := by decide
