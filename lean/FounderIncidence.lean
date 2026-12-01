import Std

namespace FounderIncidence

/-- On-minus-off prevalence counts conceal incident and resolved transitions. -/
theorem net_identity (persist incident resolved : Int) :
    (persist + incident) - (persist + resolved) = incident - resolved := by
  omega

/-- An incident count is feasible exactly when all four cells of the binary
    paired table reconstructed from the two margins are nonnegative. -/
theorem sharp_interval (n off on incident : Int) :
    (0 ≤ incident ∧ 0 ≤ on - incident ∧ 0 ≤ off - on + incident ∧
      0 ≤ n - off - incident) ↔
    max 0 (on - off) ≤ incident ∧ incident ≤ min on (n - off) := by
  simp only [Int.max_def, Int.min_def]
  split <;> split <;> omega

/-- If both arm margins fit the roster, either bound is attainable by a
    nonnegative integer table with precisely those margins. -/
theorem endpoint_witness (n off on : Int)
    (ho : 0 ≤ off) (hi : off ≤ n) (hp : 0 ≤ on) (hq : on ≤ n) :
    (∀ i : Int, i = max 0 (on - off) ∨ i = min on (n - off) →
      ∃ nn np pn pp : Int,
        0 ≤ nn ∧ 0 ≤ np ∧ 0 ≤ pn ∧ 0 ≤ pp ∧
        nn + np + pn + pp = n ∧ pn + pp = off ∧ np + pp = on ∧ np = i) := by
  intro i h
  refine ⟨n - off - i, i, off - on + i, on - i, ?_⟩
  simp only [Int.max_def, Int.min_def] at h
  split at h <;> split at h <;> omega

end FounderIncidence
