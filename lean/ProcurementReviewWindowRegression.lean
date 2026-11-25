import ProcurementReviewWindow

open ProcurementReviewWindow

-- With time denominators 4, 5, and 14 respectively.
example : selectiveAdvantage 4 3 = 20 := by decide
example : selectiveAdvantage 5 4 = -10 := by decide
example : selectiveAdvantage 14 11 = 0 := by decide

-- Lossy confirmation: 2/100 and 32/100 confirmed, regardless of charge stage.
example : (250 - loss 4 4 40 32) - (0 - loss 4 4 5 2) = -10 := by decide
example : (250 - loss 4 4 32 32) - (0 - loss 4 4 2 2) = 10 := by decide
