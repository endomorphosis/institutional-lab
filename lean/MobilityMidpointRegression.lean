import MobilityMidpoint

open MobilityMidpoint

example : distance 6 6 < distance 6 2 ∧ distance 6 6 < distance 6 10 := by decide
example : distance 4 6 = distance 4 2 := by decide
example : distance 8 6 = distance 8 10 := by decide
example : ¬ (distance 9 6 < distance 9 2 ∧ distance 9 6 < distance 9 10) := by decide
