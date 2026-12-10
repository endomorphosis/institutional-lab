import NhsRttStockFlow

open NhsRttStockFlow

example : residual 7124952 1925831 (319211 + 1370774) 7014879 = 345919 := by decide
example : (7124952 : Int) - 7014879 = 110073 ∧
    (1925831 : Int) - (319211 + 1370774) = 235846 := by decide
example : residual 3028 873 (8 + 1103) 3165 = -375 := by decide
example : (346294 : Int) - 375 = 345919 ∧ (346294 : Int) + 375 = 346669 := by decide
