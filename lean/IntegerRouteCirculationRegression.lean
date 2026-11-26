import IntegerRouteCirculation

open IntegerRouteCirculation

example (r : Routes) (hn : nonnegative r) (hb : balanced r) (hg : gross r = 2) :
    score r = 0 := by
  obtain ⟨k, q, hq, hs, hg'⟩ := necessary_lattice r hn hb
  rw [hg, Int.max_def] at hg'
  split at hg' <;> omega

example (r : Routes) (hn : nonnegative r) (hb : balanced r) :
    gross r ≠ 1 := by
  obtain ⟨k, q, hq, _, h⟩ := necessary_lattice r hn hb
  intro hg
  rw [hg, Int.max_def] at h
  split at h <;> omega

example : ∃ r : Routes, nonnegative r ∧ balanced r ∧ fits r 10 12 15 ∧ gross r = 5 ∧ score r = 3 := by
  apply (exact_support 10 12 15 5 3 (by decide) (by decide) (by decide)).2
  exact ⟨1, 1, by decide, by decide, by decide⟩

-- Scaling this table by one third gives the fractional witness at gross two.
example :
    let r : Routes := ⟨2, 0, 2, 0, 2, 0⟩
    nonnegative r ∧ balanced r ∧ fits r 30 36 45 ∧ gross r = 6 ∧ score r = 6 := by
  dsimp [nonnegative, balanced, fits, gross, score]
  decide
