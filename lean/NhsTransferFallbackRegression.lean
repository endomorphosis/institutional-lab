import NhsTransferFallback
open NhsTransferFallback
example : releasedGain 1 1 2 8 1 3 0 = 1 := by decide
example : releasedGain 1 1 2 8 1 3 2 = -1 := by decide
example : moves (protectedGain 1 8 8) 1 = 0 := by decide
example : moves (protectedGain 1 8 2) 1 = 1 := by decide
