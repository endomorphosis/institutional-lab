import AuditLinkageStress

/-! The cost guarantee assumes a descending list of known costs.
This says nothing about outcomes, random order, or actual audit work. -/
namespace AuditQuotaPreflight
open AuditLinkageStress

theorem every_quota_subset_fits (h : xs.Pairwise (· ≥ ·))
    (cap : prefixMass k xs ≤ budget) (candidate : Pick k xs cost) :
    cost ≤ budget :=
  Nat.le_trans (top_k_sharp candidate h) cap

theorem insufficient_cap_has_witness (h : budget < prefixMass k xs) :
    ∃ cost, Pick k xs cost ∧ budget < cost :=
  ⟨_, prefix_attainable k xs, h⟩

theorem universal_cap_iff (h : xs.Pairwise (· ≥ ·)) :
    (∀ c, Pick k xs c → c ≤ budget) ↔ prefixMass k xs ≤ budget := by
  constructor
  · intro all
    exact all _ (prefix_attainable k xs)
  · intro cap c pick
    exact every_quota_subset_fits h cap pick

end AuditQuotaPreflight
