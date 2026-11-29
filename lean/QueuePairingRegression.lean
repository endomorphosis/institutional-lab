import QueuePairing

open QueuePairing

example : baseline [(true, false), (false, true)] = reversed [(true, false), (false, true)] := by decide
example : gains [(true, false), (false, true)] + losses [(true, false), (false, true)] = 2 := by decide
example : baseline [(true, true), (false, false)] = reversed [(true, true), (false, false)] := by decide
