import SharedCollectionStock
open SharedCollectionStock

-- Scale both probability laws by four, preserving the shared stock at eight.
example : advantage (-4) 4 0 0 = -4 := by decide
example : advantage (-4) 4 0 2 = 4 := by decide
example : advantage (-4) 2 0 2 = 0 := by decide

-- Both monotone paired witnesses have zero overlap for compliance.
example : collected 6 6 8 1 1 0 = 12 := by decide
example : collected 6 6 8 2 2 0 = 24 ∧ collected 6 6 8 2 2 2 = 16 := by decide

example : advantage (8 - 2 * min 13 6) (2 * min 13 6 - min 13 12) 0 2 = -4 := by decide
