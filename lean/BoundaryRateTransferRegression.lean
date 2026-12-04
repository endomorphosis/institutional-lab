import BoundaryRateTransfer

open BoundaryRateTransfer

-- Same signed residual ordering, opposite rankings by absolute error.
example : magnitude (-34) < magnitude 86 := by decide
example : magnitude ((-34) + (-99)) > magnitude (86 + (-99)) := by decide
example : magnitude ((-34) + (-26)) = magnitude (86 + (-26)) := by decide
