import SuccessionDeposition

open SuccessionDeposition

example : observe ⟨2, true⟩ ⟨10, false⟩ = (2, 12, 1) := by decide
example : observe ⟨2, false⟩ ⟨10, true⟩ = (2, 12, 1) := by decide
example : byHorizon 5 ⟨2, true⟩ ⟨10, false⟩ = 1 := by decide
example : byHorizon 5 ⟨2, false⟩ ⟨10, true⟩ = 0 := by decide
-- Show rounding-band extrema, not merely a one-sided implication.
example : 31 * 451 ≤ 200 * 70 ∧ 200 * 74 ≤ 33 * 451 := by decide
example : 97 * 386 ≤ 200 * 188 ∧ 200 * 191 ≤ 99 * 386 := by decide
example : 113 * 124 ≤ 200 * 71 ∧ 200 * 71 ≤ 115 * 124 := by decide
