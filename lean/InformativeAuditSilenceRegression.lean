import InformativeAuditSilence

open InformativeAuditSilence

example : above 31 248 11 20 := by decide
example : ¬ above 589 372 11 20 := by decide
example : ¬ above 620 620 11 20 := by decide
example : above 480 760 11 20 := by decide
example : ¬ above 760 480 11 20 := by decide
example : ¬ above 480 760 19 31 := by decide
example : scaledAdvantage 992 4 31 248 = 124 := by decide
example : scaledAdvantage 992 4 480 760 = -128 := by decide
