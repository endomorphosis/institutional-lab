import Std

/-! Cutoff accounting for a scheduled partial release before an unchanged full date. -/
namespace SplitBenefitSchedule

def regularBy (full total day : Nat) : Nat := if full ≤ day then total else 0

def splitBy (early full part total day : Nat) : Nat :=
  if full ≤ day then total else if early ≤ day then part else 0

theorem split_amount_dominates (early full part total day : Nat) :
    regularBy full total day ≤ splitBy early full part total day := by
  by_cases h : full ≤ day <;> simp [regularBy, splitBy, h]

theorem full_threshold_unchanged (early full part total day : Nat) (h : part < total) :
    total ≤ splitBy early full part total day ↔ full ≤ day := by
  have hn : ¬ total ≤ part := by omega
  have hz : ¬ total ≤ 0 := by omega
  by_cases hf : full ≤ day
  · simp [splitBy, hf]
  · by_cases he : early ≤ day <;> simp [splitBy, hf, he, hn, hz]

theorem low_threshold_moves_earlier (early full part total day need : Nat)
    (ordered : early ≤ full) (positive : 0 < need) (within : need ≤ part)
    (bounded : part ≤ total) :
    need ≤ splitBy early full part total day ↔ early ≤ day := by
  have hn : ¬ need ≤ 0 := by omega
  by_cases hf : full ≤ day
  · have he : early ≤ day := by omega
    have ht : need ≤ total := by omega
    simp [splitBy, hf, he, ht]
  · by_cases he : early ≤ day <;> simp [splitBy, hf, he, within, hn]

theorem high_threshold_unchanged (early full part total day need : Nat)
    (above : part < need) (bounded : need ≤ total) :
    need ≤ splitBy early full part total day ↔ full ≤ day := by
  have hn : ¬ need ≤ part := by omega
  have hz : ¬ need ≤ 0 := by omega
  by_cases hf : full ≤ day
  · simp [splitBy, hf, bounded]
  · by_cases he : early ≤ day <;> simp [splitBy, hf, he, hn, hz]

end SplitBenefitSchedule
