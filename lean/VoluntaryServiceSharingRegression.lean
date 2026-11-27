import VoluntaryServiceSharing

open VoluntaryServiceSharing

example : (quantity 0 5000, quantity 100 5000, quantity 500 25000) = (0, 0, 0) := by decide
example : (quantity 101 3837, quantity 101 3838, quantity 101 9000) = (37, 38, 50) := by decide
example : twiceAdvantage (quantity 499 (499 * 38)) 499 = 200 := by decide
example : twiceAdvantage (quantity 101 9000) 101 = 5000 := by decide
