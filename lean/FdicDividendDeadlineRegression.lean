import FdicDividendDeadline
open FdicDividendDeadline

example : availableAt 10 5 [(5, 7), (6, 8)] = 17 := by decide
example : availableAt 10 0 [(0, 7)] = 17 := by decide
example : availableAt 10 8 [(7, 2), (3, 8), (9, 100)] = 20 := by decide
example : availableAt 0 365 [(366, 9), (365, 4), (365, 6)] = 10 := by decide
example : canFund 20000 50000 365 (delayed 0) := by
  change 50000 ≤ availableAt 20000 365 (delayed 0)
  decide
example : ¬ canFund 20000 50000 365 (delayed 208) := by
  change ¬ 50000 ≤ availableAt 20000 365 (delayed 208)
  decide
example : totalDividends (delayed 208) = 78495 := by decide
example : availableAt 20000 365 (delayed 207) = 52936 := by decide
