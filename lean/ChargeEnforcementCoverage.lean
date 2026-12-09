import Std.Tactic

namespace ChargeEnforcementCoverage

/-- At fixed route denominators, both orderings are possible if the
    two endpoint completions straddle the comparator. This is not a
    causal comparison or a proof that any pending outcome will occur. -/
theorem rank_can_reverse (known pending servedTotal otherYes otherTotal : Nat)
    (lo : known * otherTotal < otherYes * servedTotal)
    (hi : otherYes * servedTotal < (known + pending) * otherTotal) :
    (∃ extra, extra ≤ pending ∧ (known + extra) * otherTotal < otherYes * servedTotal) ∧
    (∃ extra, extra ≤ pending ∧ otherYes * servedTotal < (known + extra) * otherTotal) := by
  constructor
  · exact ⟨0, Nat.zero_le _, by simpa using lo⟩
  · exact ⟨pending, Nat.le_refl _, hi⟩

theorem audit_frame_crosscheck :
    (69 : Nat) + 11 + 375 + 86 = 541 ∧
    (57 : Nat) + 29 = 86 ∧
    (541 : Nat) + 86 + 23 = 650 ∧
    (69 : Nat) + 57 = 126 ∧
    (11 : Nat) + 29 = 40 ∧
    (375 : Nat) + 86 + 23 = 484 := by decide

theorem audit_resolved_only_served_higher :
    (57 : Nat) * 80 < 69 * 86 := by decide

theorem audit_admissible_completions_reverse_rank :
    (∃ extra : Nat, extra ≤ 461 ∧ (69 + extra) * 86 < 57 * 541) ∧
    (∃ extra : Nat, extra ≤ 461 ∧ 57 * 541 < (69 + extra) * 86) :=
  rank_can_reverse 69 461 541 57 86 (by decide) (by decide)

theorem audit_full_frame_completion_endpoints :
    (∃ extra : Nat, extra ≤ 484 ∧ 126 + extra = 126) ∧
    (∃ extra : Nat, extra ≤ 484 ∧ 126 + extra = 610) := by
  exact ⟨⟨0, by decide, by decide⟩, ⟨484, by decide, by decide⟩⟩

end ChargeEnforcementCoverage
