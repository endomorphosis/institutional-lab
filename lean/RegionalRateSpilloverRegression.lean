import RegionalRateSpillover

open RegionalRateSpillover

-- Use a rate denominator of 100; pooled capacity is 400.
example : levy 150 50 200 35 60 45 = 17250 := by decide
example : levy 130 70 200 35 60 45 = 17750 := by decide
example : 40 * (levy 130 70 200 35 60 45 - levy 150 50 200 35 60 45) =
    400 * 50 := by decide

-- Published payable 2027 proposed inputs, normalized to denominator 10^8.
example : (67453918 : Int) < 138273000 ∧ (138273000 : Int) < 171521932 := by decide
