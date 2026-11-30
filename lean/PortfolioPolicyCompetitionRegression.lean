import PortfolioPolicyCompetition
open PortfolioPolicyCompetition

-- The local half share stays fixed; the common share scale is eight.
example : margin 4 0 (-1) 4 0 = -4 := by decide
example : margin 4 1 (-1) 4 0 = 0 := by decide
example : margin 4 2 (-1) 4 0 = 4 := by decide
example : margin 4 2 1 (-4) 0 = -4 := by decide
