import ShedPanel

open ShedPanel

example : lagCovered 2 3 = 5 ∧ nowCovered 2 4 = 6 ∧ targetMass 2 3 4 1 = 10 := by decide
example : lagCovered 2 3 * 10 < nowCovered 2 4 * 10 := by decide
example : lagCovered 1 4 = nowCovered 1 4 := by decide
example : 2*10 < 2*(10+20) := by decide
