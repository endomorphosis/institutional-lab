import BrierContrast
open BrierContrast
example : categoricalNumerator 1 2 5 = 70 := by decide
example : scaledScore 1 2 5 = 14 := by decide
example : scaledScore 1 2 5 - scaledScore 3 2 5 = 0 := by decide
example : scaledScore 0 1 1 - scaledScore 1 1 1 = 2 := by decide
example : scaledScore 1 0 1 - scaledScore 0 0 1 = 2 := by decide
-- Signed replica-derived numerators are algebraically supported, not clipped.
example : scaledScore (-1) 2 5 = 30 := by decide
example : scaledScore 7 2 5 = 62 := by decide
