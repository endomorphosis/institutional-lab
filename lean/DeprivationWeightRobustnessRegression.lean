import DeprivationWeightRobustness

open DeprivationWeightRobustness

-- Factor out the common 240-record denominator for the full panel.
example : blend 22 11 (blend 22 10 1 (-3)) (blend 22 10 14 (-15)) = 0 := by decide
example : blend 2 1 (blend 2 0 (-22) (-15)) (blend 2 0 (-21) (-21)) = -86 := by decide
