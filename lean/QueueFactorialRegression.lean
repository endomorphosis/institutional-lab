import QueueFactorial

open QueueFactorial

example : interaction 33 35 32 36 = 2 := by decide

-- Equal aggregate contrasts do not constrain the number of changed identities.
example : interaction (28 + 5) (28 + 7) (31 + 2) (31 + 4) = 0 := by decide

example : interaction 33 35 36 34 = -4 := by decide

example : interaction 33 35 32 34 = 0 := by decide
