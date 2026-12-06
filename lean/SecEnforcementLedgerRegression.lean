import SecEnforcementLedger

open SecEnforcementLedger

example : shortfall (346480 + 256850 + 858993) 1696453 = 0 := by decide
example : 7550677 > 2091338 ∧ 205383 < 506481 := by decide
example : 512851 + 237421 + 822257 = 900040 + 66527 + 128823 + 477139 := by decide
