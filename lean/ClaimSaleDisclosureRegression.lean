import ClaimSaleDisclosure

open ClaimSaleDisclosure

-- Scale entire payoffs by 28. Retained = 7; sold = 21.
example : seller 112 7 0 21 5 5 - seller 0 7 0 21 12 5 = 63 := by decide
example : seller 112 7 9 12 5 7 - seller 0 7 9 12 12 7 = 0 := by decide
example : seller 112 7 21 0 5 0 - seller 0 7 21 0 12 0 = -84 := by decide
