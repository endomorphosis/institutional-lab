import RegionalLevyApportionment

open RegionalLevyApportionment

-- Rates normalized to denominator 1000.
example : localPortion 8000000000 3600000 350 = 6740000000 := by decide
example : localPortion 8000000000 3000000 350 = 6950000000 := by decide
example : areawide 3600000 337 - areawide 3600000 350 = -46800000 := by decide

-- Dakota County: rate numerator over 10,000,000, before rounding dollars.
example : (5518290 : Int) < 5561377 ∧
    areawide 5561377 5162847 < areawide 5518290 6013581 := by decide
