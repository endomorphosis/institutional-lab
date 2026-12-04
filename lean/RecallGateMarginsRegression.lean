import RecallGateMargins

open RecallGateMargins

example : statewideThreshold 12464235 = 1495709 := by decide
example : (1719900 : Int) - 224191 = 1495709 := by decide
example : (1719900 : Int) - 224192 < 1495709 := by decide
example : countyThreshold 615 = 7 := by decide
example : (4894473 : Int) - ((4894473 + 7944092) / 2 + 1) = -1524810 := by decide
