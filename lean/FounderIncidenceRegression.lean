import FounderIncidence

open FounderIncidence

example (h : 0 ≤ (1 : Int) ∧ 0 ≤ (7 : Int) - 1 ∧
    0 ≤ (5 : Int) - 7 + 1 ∧ 0 ≤ (10 : Int) - 5 - 1) : False := by
  have bound := ((sharp_interval 10 5 7 1).mp h).1
  exact (by decide : ¬ max (0 : Int) (7 - 5) ≤ 1) bound

example : 0 ≤ (5 : Int) ∧ 0 ≤ (7 : Int) - 5 ∧
    0 ≤ (5 : Int) - 7 + 5 ∧ 0 ≤ (10 : Int) - 5 - 5 :=
  (sharp_interval 10 5 7 5).mpr (by decide)
