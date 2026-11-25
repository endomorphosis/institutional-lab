import RetainedOwnership
open RetainedOwnership

example : exampleAdvantage 1 0 0 0 = -6 := by decide
example : exampleAdvantage 4 1 0 0 = 4 := by decide
example : exampleAdvantage 4 1 1 0 = -8 := by decide
example : exampleAdvantage 14 3 0 0 = 0 := by decide
example : exampleAdvantage 16 5 1 0 = 0 := by decide
example : exampleAdvantage 1 1 0 0 = 22 := by decide
example : exampleAdvantage 1 1 0 8 = 22 := by decide
