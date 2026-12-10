import RailTransfer
open RailTransfer

example : oldDays 0 28 1 = 1 ∧ newDays 0 28 1 = 27 := by decide
example : oldDays 0 91 54 + newDays 0 91 54 = 91 := by decide
example : gaCrossMult 0 1 > 0 ∧ gaCrossMult 1 2 < 0 ∧ gaCrossMult 1 1 < 0 := by decide
example : gaCrossMult 606508 1296455 = 0 := by decide
