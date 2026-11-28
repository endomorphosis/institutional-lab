import OriginDestinationEndpoints

example : (93 : Int) = 110 - 12 - 23 + 18 := by decide
example : (103 : Int) - 98 = 6 - 1 ∧
          (103 : Int) + 98 = 6 + 1 + 2*97 := by decide
example : -(4 + 20) ≤ (4 : Int) - 20 ∧ (4 : Int) - 20 ≤ 4 + 20 := by decide
