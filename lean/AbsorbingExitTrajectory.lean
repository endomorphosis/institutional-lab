import Std

namespace AbsorbingExitTrajectory

/-- Exact masses on the nine allowed paths; early exits retain their cause.
With a common positive scale, integer masses represent rational weights. -/
structure Paths where
  early : Fin 4 → Int
  late : Fin 4 → Int
  continuing : Int

def byFive (p : Paths) (c : Fin 4) : Int := p.early c + p.late c

theorem recover_late (p : Paths) (c : Fin 4) :
    p.late c = byFive p c - p.early c := by
  unfold byFive
  omega

theorem cause_monotone (p : Paths) (c : Fin 4) (h : 0 ≤ p.late c) :
    p.early c ≤ byFive p c := by
  unfold byFive
  omega

theorem determined_by_margins (p q : Paths) (early : p.early = q.early)
    (last : byFive p = byFive q) (survive : p.continuing = q.continuing) : p = q := by
  have later : p.late = q.late := by
    funext c
    rw [recover_late p c, recover_late q c, early, last]
  cases p
  cases q
  congr

/-- When the same path is used at both horizons, separate horizon extrema
remain valid outer bounds. They need not be attainable on a single path. -/
theorem paired_within_outer (a b loA hiA loB hiB : Int)
    (hA : loA ≤ a ∧ a ≤ hiA) (hB : loB ≤ b ∧ b ≤ hiB) :
    loA + loB ≤ a + b ∧ a + b ≤ hiA + hiB := by omega

end AbsorbingExitTrajectory
