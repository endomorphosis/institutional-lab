import Lean

/-! Conditional restrictions on additive score intervals in common integer
mass units. The selected score is assumed admissible; data linkage is not proved. -/
namespace LeaderFollowupBounds

theorem fix_missing_nested (lo hi v otherLo otherHi : Int)
    (hvLo : lo ≤ v) (hvHi : v ≤ hi) :
    otherLo + lo ≤ otherLo + v ∧ otherHi + v ≤ otherHi + hi := by
  constructor
  · omega
  · omega

theorem retained_completion_is_covered (v lo hi other : Int)
    (covered : lo ≤ other ∧ other ≤ hi) :
    lo + v ≤ other + v ∧ other + v ≤ hi + v := by
  omega

end LeaderFollowupBounds
