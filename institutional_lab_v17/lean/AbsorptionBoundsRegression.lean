import AbsorptionBounds
open AbsorptionBounds
-- Nontrivial recurrence s(k)=2^k, denominator 3^k, tolerance 1/10.
example : 10 * 2^30 < 1 * 3^30 :=
  rationalTailCutoff 2 1 10 30 (by decide) (by decide) (by decide)
-- Degenerate certain-absorption case is covered, including zero numerator.
example : 100 * 0^100 < 1 * 1^100 :=
  rationalTailCutoff 0 1 100 100 (by decide) (by decide) (by decide)
-- Uniform contraction is essential: survival ratio 1 never falls below 1/2.
example : ¬ (2 * 3^10 < 1 * 3^10) := by decide
-- The cutoff cannot simply be omitted.
example : ¬ (10 * 2^1 < 1 * 3^1) := by decide
