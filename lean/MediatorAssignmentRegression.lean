import MediatorAssignment

open MediatorAssignment

example : observed id mediated true = (true, 2) := by decide
example : observed id offsetByAssignment false = (false, 1) := by decide
example : offsetByAssignment true false = 3 ∧ offsetByAssignment false true = 0 := by decide
