import Lean

namespace AdmissionMoverPartition

structure MoverBuckets where
  away : Int
  home : Int
  nonclosing : Int

def distinct (x : MoverBuckets) : Int :=
  x.away + x.home + x.nonclosing

def relativeChange (nTight nWide cTight cWide : Int) : Int :=
  (nWide - nTight) - (cWide - cTight)

def project (f : MoverBuckets → Int) (nTight nWide cTight cWide : MoverBuckets) : Int :=
  relativeChange (f nTight) (f nWide) (f cTight) (f cWide)

-- Applies to exit-on totals when the matching off arms have no movers.
theorem split_change (nTight nWide cTight cWide : MoverBuckets) :
    project distinct nTight nWide cTight cWide =
      project MoverBuckets.away nTight nWide cTight cWide +
      project MoverBuckets.home nTight nWide cTight cWide +
      project MoverBuckets.nonclosing nTight nWide cTight cWide := by
  unfold project relativeChange distinct
  omega

theorem away_not_forced_by_positive_total :
    ∃ nTight nWide cTight cWide : MoverBuckets,
      0 < project distinct nTight nWide cTight cWide ∧
      project MoverBuckets.away nTight nWide cTight cWide < 0 := by
  refine ⟨⟨1, 0, 0⟩, ⟨0, 0, 2⟩, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩, ?_⟩
  decide

end AdmissionMoverPartition
