import RoutedLevySupport

open RoutedLevySupport

-- Values in units of 0.00001 of the synthetic levy unit.
-- Equal 50% rates: bounds are 0 and 1.2625 against a private gain of 1.
example : incremental 21500000 25000000 3378750 = 0 := by decide
example : incremental 21500000 25000000 3626250 = 126250 := by decide

-- Same baseline headroom and same routes. Only the rate split changes.
example : incremental 21500000 25000000 3527250 = 27250 := by decide
example : incremental 21500000 25000000 3675750 = 175750 := by decide

-- Prior shortfall 15; a loss of 27.03 increases it by only 27.03.
example : incremental 21500000 20000000 2703000 = 2703000 := by decide
