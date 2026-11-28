import PairedOneHotBrier

open PairedOneHotBrier

example : loss4 80 10 5 5 100 - loss4 75 20 3 2 100 = -488 := by decide
example : (3 * 12 + (-5) * 7) - (3 * 10 + (-5) * 2) = (-19 : Int) := by decide
