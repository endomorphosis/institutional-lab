import LevyCeilingExit

open LevyCeilingExit

-- Rates as percentages: ceiling and budget amounts are in dollar-hundredths.
example : ceiling 20000000 3600000 35 35 = 826000000 := by decide
example : fundingGap 800000000 (ceiling 20000000 3000000 35 35) = 0 := by decide
example : fundingGap 800000000 (ceiling 19800000 3000000 35 35) = 2000000 := by decide
example : unfunded 800000000 (ceiling 19800000 3000000 35 35) 2000000 = 0 := by decide
example : unfunded 800000000 (ceiling 19800000 3000000 35 35) 1500000 = 500000 := by decide
