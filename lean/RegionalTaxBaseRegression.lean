import RegionalTaxBase

open RegionalTaxBase

example : scaledCapacity 8 3 3 2 1000 500 - scaledCapacity 8 3 3 2 1000 400 = 40*60 ∧
    scaledCapacity 8 3 3 2 1000 500 - scaledCapacity 8 3 3 2 900 400 = 40*75 := by decide

example : -(60 + 15 : Int) - 5 - 20 + 100 = 0 := (external_leakage 60 15 5 20 100 (by decide)).2
example : ¬ (70 : Int) ≤ 60 ∧ (70 : Int) ≤ 60 + 15 :=
  boundary_changes_threshold 60 15 70 (by decide) (by decide)
example : 5 * (40 : Int) = 2 * 100 ∧ 8 * (15 : Int) = 3 * 40 ∧
    8 * (5 : Int) = 40 ∧ 2 * (20 : Int) = 40 := by decide
