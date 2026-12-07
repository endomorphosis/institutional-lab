import CityFhepsHold

open CityFhepsHold

example : 2 < 4 ∧ 4 ≤ (2 : Nat)+3 := by decide
example : collectible 3 (2+3-4) true = 1 ∧ outstanding 3 (2+3-4) true = 2 := by decide
example : collectible 3 (2+3-4+2) true = 3 := by decide
example : collectible 3 (2+3-4+2) false = 0 := by decide
