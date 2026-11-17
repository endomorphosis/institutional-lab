import DecompositionOrder
open DecompositionOrder

-- Positive weights and probability numerators can give opposite composition signs.
-- These two cells partition a common-denominator population at both endpoints.
example : compositionFirst 20 30 80 + compositionFirst 80 70 20 = 600 := by decide
example : compositionLast 20 30 10 + compositionLast 80 70 40 = -300 := by decide
example : change 20 30 80 10 + change 80 70 20 40 = -100 := by decide
example : interaction 20 30 80 10 + interaction 80 70 20 40 = -900 := by decide
example : (30-20)*(10+80) + (70-80)*(40+20) = (300 : Int) := by decide
-- Equal rates and equal weights respectively remove the interaction.
example (w0 w1 r : Int) : interaction w0 w1 r r = 0 := by simp [interaction]
example (w r0 r1 : Int) : interaction w w r0 r1 = 0 := by simp [interaction]
