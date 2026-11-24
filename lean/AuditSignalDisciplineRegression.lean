import AuditSignalDiscipline

open AuditSignalDiscipline

-- Common denominator is 10²: coverage 5/10, penalty 10, net gain 2.
example : deviation 2 100 5 10 8 1 true false = -150 := by decide
example : deviation 2 100 5 10 8 5 true false = 50 := by decide
example : deviation 2 100 10 10 8 8 true false = 200 := by decide
example : deviation 2 100 5 10 1 8 true false = 550 := by decide
example : deviation 2 100 5 10 1 8 false true = -150 := by decide
example : deviation 2 100 5 10 8 4 true false = 0 := by decide
