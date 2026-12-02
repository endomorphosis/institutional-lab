import ClaimSaleWarranty

open ClaimSaleWarranty

-- Base and result use a scale of 16; the amount of cover uses quarters.
example : gap (-48) 21 5 3 = 0 := by unfold gap residual paid; decide
example : gap (-48) 21 6 3 = -3 := by unfold gap residual paid; decide
example : gap (-48) 21 6 1 = -33 := by unfold gap residual paid; decide
example : gap (-48) 21 24 4 = -48 := by unfold gap residual paid; decide
example : gap (-48) 21 9 4 = 0 := by unfold gap residual paid; decide
