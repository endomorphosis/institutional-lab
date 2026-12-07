import PatentReopenClock
open PatentReopenClock
example : bind true true true true 31 = some 31 := by decide
example : bind true false true true 31 = none := by decide
example : elapsed (reset (some 31)) 40 42 = none := by decide
example : elapsed (some 31) 40 39 = some 0 := by decide
