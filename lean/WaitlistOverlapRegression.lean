import WaitlistOverlap

open WaitlistOverlap

example : initial 24 6 = 30 ∧ later 24 5496 = 5520 := by decide
example : changed 6 5496 = 5502 ∧ 5496 - 6 = (5490 : Nat) := by decide
