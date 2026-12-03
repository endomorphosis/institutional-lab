import IncidentOverlapMoments

open IncidentOverlapMoments

example : conditioned 3 3 0 2 = pooled 3 3 0 2 := by decide
example : conditioned 3 2 1 2 = 14 ∧ pooled 3 2 1 2 = 15 := by decide
example : conditioned 2 3 1 2 = 16 ∧ pooled 2 3 1 2 = 15 := by decide
