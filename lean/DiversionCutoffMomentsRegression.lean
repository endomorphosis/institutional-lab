import DiversionCutoffMoments

open DiversionCutoffMoments

example : -42613 * 12 ≤ cash 0 0 4 6 0 2 0 ∧ cash 0 0 4 6 0 2 0 ≤ 52955 * 12 :=
  expected_bounds 0 0 4 6 0 2 0 12 (by decide) (by decide) (by decide)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)

example : -42613 * 12 ≤ cash 1 0 0 8 3 0 0 ∧ cash 1 0 0 8 3 0 0 ≤ 52955 * 12 :=
  expected_bounds 1 0 0 8 3 0 0 12 (by decide) (by decide) (by decide)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
