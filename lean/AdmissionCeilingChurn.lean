import FounderIncidence

namespace AdmissionCeilingChurn

structure Table where
  neither : Nat
  tightOnly : Nat
  wideOnly : Nat
  both : Nat

def net (t : Table) : Int :=
  (t.both : Int) + t.wideOnly - ((t.both : Int) + t.tightOnly)

theorem net_is_gains_minus_losses (t : Table) :
    net t = (t.wideOnly : Int) - t.tightOnly := by
  unfold net
  omega

theorem relative_net_split (neo alternative : Table) :
    net neo - net alternative =
      ((neo.wideOnly : Int) - alternative.wideOnly) -
      ((neo.tightOnly : Int) - alternative.tightOnly) := by
  rw [net_is_gains_minus_losses, net_is_gains_minus_losses]
  omega

/-- Given only the same-roster arm margins, the lost count (tight only)
    can be any integer in this interval, by the binary paired-table lemma. -/
theorem losing_count_feasible (n tight wide lost : Int) :
    (0 ≤ lost ∧ 0 ≤ tight - lost ∧ 0 ≤ wide - tight + lost ∧
      0 ≤ n - wide - lost) ↔
    max 0 (tight - wide) ≤ lost ∧ lost ≤ min tight (n - wide) :=
  FounderIncidence.sharp_interval n wide tight lost

/-- Even a positive total crossing change does not imply a nested mover set. -/
theorem positive_net_with_losses :
    ∃ t : Table, 0 < net t ∧ 0 < t.tightOnly := by
  exact ⟨⟨1, 1, 2, 1⟩, by decide, by decide⟩

end AdmissionCeilingChurn
