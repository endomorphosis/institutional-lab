import ReciprocalServiceMonitoring

open ReciprocalServiceMonitoring

example : score 0 20 79 100 < 0 ∧ score 0 20 80 100 = 0 ∧
    0 < score 0 20 81 100 := by decide
example : 0 < score 0 0 1 1 ∧ score 1 0 1 1 = 0 ∧ score 2 0 1 1 < 0 := by decide
example : score 0 1 3 3 = 0 := by decide
