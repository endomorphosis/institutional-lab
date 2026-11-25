import ProcurementWindowHold

open ProcurementWindowHold

example : scaledAdvantage 0 = 20 := by decide
example : scaledAdvantage 1 = -50 := by decide
example : scaledAdvantage 2 = -120 := by decide
example : usable true false true + usable true false false = 1 := by decide
example : usable true true true + usable true false false = 2 := by decide
