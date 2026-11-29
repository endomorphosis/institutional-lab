import Std

namespace AuditMissingPairs

/-- An unidentified pair's scaled difference is bounded in magnitude
by its positive weight; for many pairs use their total weight. -/
theorem bounded_completion (observed missing allocation : Int)
    (lo : -missing ≤ allocation) (hi : allocation ≤ missing) :
    observed - missing ≤ observed + allocation ∧
      observed + allocation ≤ observed + missing := by
  omega

/-- Linking known identities replaces some formerly unidentified weight by
its observed value, always narrowing the interval for the same target. -/
theorem linked_interval_nested (observed recovered linked remaining : Int)
    (lo : -linked ≤ recovered) (hi : recovered ≤ linked) :
    observed - (linked + remaining) ≤ observed + recovered - remaining ∧
      observed + recovered + remaining ≤ observed + (linked + remaining) := by
  omega

theorem both_endpoints_attained (observed missing : Int) (h : 0 ≤ missing) :
    (∃ a : Int, -missing ≤ a ∧ a ≤ missing ∧ observed + a = observed - missing) ∧
      (∃ a : Int, -missing ≤ a ∧ a ≤ missing ∧ observed + a = observed + missing) := by
  exact ⟨⟨-missing, by omega, by omega, by omega⟩, ⟨missing, by omega, by omega, by omega⟩⟩

end AuditMissingPairs
