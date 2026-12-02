import AsymmetricSaleDisclosure

open AsymmetricSaleDisclosure

-- Masses scaled by 16. Mixed quotes checked on a further doubled cash scale.
example : gap 4 3 9 9 3 64 12 5 12 = -27 := by unfold gap seller; decide
example : gap 4 3 9 9 3 64 12 5 5 = 15 := by unfold gap seller; decide
example : gap 4 3 9 9 3 128 24 10 15 = 0 := by unfold gap seller; decide
example : gap 4 9 3 3 9 128 24 10 19 = 0 := by unfold gap seller; decide
example : (5 + 9 : Int) * 15 = 5 * 24 + 9 * 10 := by decide
example : (9 + 5 : Int) * 19 = 9 * 24 + 5 * 10 := by decide
