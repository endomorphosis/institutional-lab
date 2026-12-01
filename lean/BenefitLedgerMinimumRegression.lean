import BenefitLedgerMinimum

-- Thirty days, balance two, both zero and two are attainable minima.
example : (0 : Int) + 4 + 2 + 27*2 = 2 + 2 + 2 + 27*2 := by decide
example : min (0 : Int) (min 4 2) < min 2 (min 2 2) := by decide
