import StandbyExitNotice
open StandbyExitNotice

example : exits (standby 1 0 1 true 2 1) = 2 := by decide
example : (standby 0 1 1 false 10 1) = (1, 1, 0) := by decide
example : (standby 0 1 1 true 1 1) = (1, 1, 1) := by decide
