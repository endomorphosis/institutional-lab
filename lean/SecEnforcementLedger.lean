import Std

namespace SecEnforcementLedger

def shortfall (uses collections : Nat) : Nat := uses - collections

theorem shortfall_is_minimum (uses collections : Nat) :
    uses ≤ collections + shortfall uses collections ∧
      ∀ other : Nat, uses ≤ collections + other → shortfall uses collections ≤ other := by
  unfold shortfall
  constructor
  · omega
  · intro other h
    omega

theorem positive_shortfall_rules_out_collections_only (uses collections : Nat)
    (h : 0 < shortfall uses collections) : ¬ uses ≤ collections := by
  unfold shortfall at h
  omega

theorem pooled_ledger_needs_other_inflow (uses collections opening other closing : Nat)
    (h : opening + collections + other = uses + closing) :
    shortfall uses (opening + collections) ≤ other := by
  exact (shortfall_is_minimum uses (opening + collections)).2 other (by omega)

theorem gross_ranking_can_reverse_net (g₁ g₂ a₁ a₂ n₁ n₂ : Nat)
    (h₁ : g₁ = a₁ + n₁) (h₂ : g₂ = a₂ + n₂)
    (gross : g₁ > g₂) (allowance : a₁ + g₂ > a₂ + g₁) : g₁ > g₂ ∧ n₁ < n₂ := by
  exact ⟨gross, by omega⟩

theorem fy2026_displayed_shortfalls :
    shortfall 900040 237421 = 662619 ∧
    shortfall (900040 + 66527 + 128823) 237421 = 857969 ∧
    shortfall (900040 + 66527 + 128823) (512851 + 237421) = 345118 := by
  decide

end SecEnforcementLedger
