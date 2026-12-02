import RedressDenominator

-- Worst-side bounds under the wider one-point rule. Claimed dollars are
-- scaled by 100; use all of sent for a reported 99% upper bound.
example : (100 * 2329622 : Int) * 30650002 < (62 * 15241879) * 20825000 := by decide
example : (100 * 174417 : Int) * 240995 < (60 * 240994) * 3000000 := by decide
example : (98 : Int) > 64 ∧ (98 : Int) > 62 := by decide
