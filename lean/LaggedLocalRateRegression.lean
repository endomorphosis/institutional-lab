import LaggedLocalRate

-- Pleasantville at rate scale 100,000, with frozen illustrative inputs.
example : (20000000 : Int) * 33700 = 8000000 * 100000 - 3600000 * 35000 := by decide
example : (20000000 : Int) * 33934 = 8000000 * 100000 - 3600000 * 33700 := by decide
-- A single-year 600k distribution-capacity reduction raises the first rate,
-- then reverses the effect when capacity returns to its baseline.
example : (20000000 : Int) * 34750 = 8000000 * 100000 - 3000000 * 35000 := by decide
example : (20000000 : Int) * 33745 = 8000000 * 100000 - 3600000 * 34750 := by decide
