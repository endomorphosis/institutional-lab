import ReceivingHeadroomWelfare

namespace ReceivingHeadroomWelfareRegression

open ReceivingHeadroomWelfare

def twiceCombinedReduction (b c unitLoss : Int) : Int :=
  60000 - twiceExtra b c * unitLoss

example : twiceCombinedReduction 150 150 500 = 10000 := by decide
example : twiceCombinedReduction 50 250 500 = -15000 := by decide
example : twiceCombinedReduction 80 220 500 = 0 := by decide
example : twiceCombinedReduction 50 250 400 = 0 := by decide
example : twiceCombinedReduction 150 150 600 = 0 := by decide

end ReceivingHeadroomWelfareRegression
