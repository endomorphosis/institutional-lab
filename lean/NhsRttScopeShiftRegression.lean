import NhsRttScopeShift

open NhsRttScopeShift

example : commonFrameChange 7575914 7539716 0 36000 = -198 := by decide
example : commonFrameChange 7575914 7539716 0 35500 = -698 ∧
    commonFrameChange 7575914 7539716 0 36198 = 0 ∧
    commonFrameChange 7575914 7539716 0 36500 = 302 := by decide
example : commonFrameChange 7539716 7538800 36000 36916 = 0 ∧
    commonFrameChange 7539716 7538800 36000 36917 = 1 := by decide
example : commonFrameChange 7575914 7538800 0 37114 = 0 ∧
    commonFrameChange 7575914 7538800 0 37115 = 1 := by decide
