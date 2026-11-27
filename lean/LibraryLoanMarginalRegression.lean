import LibraryLoanMarginal

open LibraryLoanMarginal

example : positive (0+1) - positive 0 = 1 := by decide
example : positive (-1+1) - positive (-1) = 0 := by decide
example : positive (1-1) - positive 1 = -1 := by decide
example : positive (0-1) - positive 0 = 0 := by decide
example : positive (99612+1) + positive (83131-1) = 99612+83131 := by decide
