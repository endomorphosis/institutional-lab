import LibraryLoanAggregation

open LibraryLoanAggregation

example : pos ([7,-4,5] : List Int).sum = 8 := by decide
example : (([7,-4,5] : List Int).map pos).sum = 12 := by decide
example : 1074965 - 1849 = (1073116 : Int) := by decide
example : 0 < (99612 : Int)*1849 - 0*1074965 := by decide
