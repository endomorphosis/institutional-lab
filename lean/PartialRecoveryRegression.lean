import PartialRecovery

open PartialRecovery

example : 94338 + 158447 = 252785 := by decide
example : weighted [(94338,947)] = 89338086 := by decide
example : weighted [(94338,1000)] = 94338000 := by decide
example : 252785 < 3 * 94338 := by decide
