import ClaimWeekCoupling

example : (0 : Nat) + 0 < (0 + 0 - 3) + (2 + 2 - 3) := by decide
-- High/low pairings can be tied when capacity binds both combinations.
example : (1 : Nat) + 3 - 2 + (2 + 2 - 2) = (1 + 2 - 2) + (2 + 3 - 2) := by decide
