import ProcurementProjectLink
open ProcurementProjectLink

example : publicLedger (distinct 90 60) = publicLedger (split 90 60) := rfl
example : lineEligible 90 (split 90 60) = true := by decide
example : projectEligible 90 (distinct 90 60) = true := by decide
example : projectEligible 90 (split 90 60) = false := by decide
example : projectEligible 90 (split 40 50) = true := by decide
example : utility 100 3 50 80 10 < utility 100 0 50 10 10 := by decide
example : utility 100 3 50 30 10 > utility 100 0 50 30 10 := by decide
example : utility 100 3 50 80 10 > utility 100 0 50 30 10 := by decide
example : utility 140 3 60 112 10 = utility 140 0 60 14 10 := by decide
