import AuditLinkageStress

/-! The positive contributions to a frozen paired score have been scaled to
nonnegative integers. Negative blocks can never make a positive score smaller
when deleted; legal deletion must retain a nonempty evaluation set. -/
namespace LeaderBlockRobustness
open AuditLinkageStress

theorem positive_after_any_budgeted_loss {xs : List Nat} {k loss : Nat} {mass : Int}
    (sorted : xs.Pairwise (· ≥ ·))
    (h : (prefixMass k xs : Int) < mass) (d : Pick k xs loss) :
    0 < mass - (loss : Int) := by
  have bound : loss ≤ prefixMass k xs := top_k_sharp d sorted
  omega

theorem nonpositive_witness {xs : List Nat} {k : Nat} {mass : Int}
    (h : mass ≤ (prefixMass k xs : Int)) :
    ∃ loss, Pick k xs loss ∧ mass - (loss : Int) ≤ 0 :=
  ⟨prefixMass k xs, prefix_attainable k xs, by omega⟩

end LeaderBlockRobustness
