import PartialServiceSharing

namespace PartialServiceSharingRegression

open PartialServiceSharing

example : pricedGap 50 30 0 = 60000 := by decide
example : pricedGap 50 31 0 < 60000 := by decide
example : pricedGap 0 80 0 = 60000 := by decide
example : pricedGap 0 81 0 < 60000 := by decide
example : pricedGap 0 87 100 > 60000 := by decide
example : pricedGap 0 88 100 < 60000 := by decide
example : pricedGap 0 100 200 = 60000 := by decide

end PartialServiceSharingRegression
