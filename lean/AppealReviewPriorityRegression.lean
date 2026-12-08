import AppealReviewPriority

open AppealReviewPriority

-- Scale all masses and the extraction gain by two.
-- Same local remedy mass in both arms, different resident and action.
example : privateMargin 12 0 1 2 6 6 5 = -4 ∧
          privateMargin 12 1 0 1 6 6 5 = 1 := by decide

-- A waits if second; the same switch can tighten discipline instead.
example : privateMargin 6 1 1 0 2 2 5 = 2 ∧
          privateMargin 6 1 0 1 2 2 5 = -1 := by decide

-- Scale weights by four: lower, product and upper couplings give 0,1,2.
example : (4 : Int)-2-2+0 = 0 ∧ 4-2-2+1 = (1 : Int) ∧
          4-2-2+2 = (2 : Int) := by decide
