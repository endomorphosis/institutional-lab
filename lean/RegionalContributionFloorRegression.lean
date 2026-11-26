import RegionalContributionFloor

open RegionalContributionFloor

example : originLoss40 100 66 = 2796 ∧ originLoss40 100 67 = 2802 ∧
    originLoss40 100 100 = 3000 := by decide

example : 5507522 - 40931 = (5466591 : Int) ∧
    2 * 5466591 = (5 : Int)*2186636 + 2 ∧
    5 * 2186636 > (2 : Int)*3731374 := by decide
