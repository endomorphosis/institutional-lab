import DispatchAuthority

open DispatchAuthority

example : (reserveDelta4 1 4 2, callDelta4 1 4 3) = (-4, 1) := by decide
example : (reserveDelta4 2 5 1, reserveDelta4 2 1 1) = (6, -2) := by decide
example : (reserveDelta4 0 4 1, callDelta4 0 4 3) = (-4, 0) := by decide
