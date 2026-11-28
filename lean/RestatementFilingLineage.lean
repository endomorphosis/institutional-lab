import Std

namespace RestatementFilingLineage

/-- The fiscal-period lineage has already been checked. An ordinal filing
    day and a document's own cover marking remain attached to that filing. -/
structure Cover where
  filed : Int
  correction : Option Bool

def positiveBy (cutoff : Int) (covers : List Cover) : Bool :=
  covers.any (fun c => decide (c.filed ≤ cutoff) && (c.correction == some true))

theorem observed_positive_not_erased {cutoff earlier later}
    (h : positiveBy cutoff earlier = true) :
    positiveBy cutoff (earlier ++ later) = true := by
  unfold positiveBy at *
  simp [List.any_append, h]

theorem unchecked_amendment_preserves_history
    (cutoff : Int) (earlier : List Cover) (filed : Int) :
    positiveBy cutoff (earlier ++ [⟨filed, some false⟩]) = positiveBy cutoff earlier := by
  simp [positiveBy, List.any_append]

theorem future_filing_noninterference
    (cutoff : Int) (earlier : List Cover) (extra : Cover) (h : cutoff < extra.filed) :
    positiveBy cutoff (earlier ++ [extra]) = positiveBy cutoff earlier := by
  simp [positiveBy, List.any_append, Int.not_le.mpr h]

end RestatementFilingLineage
