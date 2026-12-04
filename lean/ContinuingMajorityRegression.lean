import ContinuingMajority

open ContinuingMajority

example : margin 153522 259953 = 23545 := by decide
example : margin 153522 309963 = -1460 := by decide
example : margin 127508 289847 = -17416 := by decide
example : margin 153522 259953 - margin 127508 289847 = 26014 + 14947 := by decide
example : margin 104389 309963 = -50593 := by decide
example : margin 104389 259953 = -25588 := by decide
