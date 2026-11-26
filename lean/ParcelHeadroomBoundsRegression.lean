import ParcelHeadroomBounds

open ParcelHeadroomBounds

example : captured 60 [0, 80] = 60 := by decide
example : captured 60 [40, 40] = 80 := by decide
example : captured 60 (packed 1 80 60) = 80 := by decide
example : captured 60 (packed 2 999 60) = 180 := by decide
example : captured 0 [40, 40] = 0 := by decide
