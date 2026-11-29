import SuccessorPolityWeight

open SuccessorPolityWeight

example : (20 - 10 : Int) * 8 < 190 - 90 :=
  (omission_positive_iff 190 90 20 10 8).mpr (by decide)

example : ¬ ((20 - 10 : Int) * 8 < 170 - 90) := by
  intro staged
  have h := (omission_positive_iff 170 90 20 10 8).mp staged
  omega

example : 0 ≤ weightedMargin [(2, 5), (1, 3)] :=
  nonnegative_weighted_margin [(2, 5), (1, 3)] (by
    intro row h
    simp at h
    rcases h with h | h <;> subst row <;> decide)
