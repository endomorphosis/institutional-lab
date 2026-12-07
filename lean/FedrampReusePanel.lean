import Std
import Init.Omega

namespace FedrampReusePanel

def witness (active reuse : Bool) (date : Option Int) (clock : Int) : Prop :=
  active = true ∧ reuse = true ∧ ∃ t, date = some t ∧ clock ≤ t

theorem fixed_witness_monotone (active reuse : Bool) (date : Option Int)
    (old new : Int) (ordered : old ≤ new) :
    witness active reuse date new → witness active reuse date old := by
  rintro ⟨a, r, t, dt, ht⟩
  exact ⟨a, r, t, dt, Int.le_trans ordered ht⟩

theorem fixed_pair_witness_monotone {α : Type} (rows : α → Prop)
    (active reuse : α → Bool) (date : α → Option Int)
    (old new : Int) (ordered : old ≤ new) :
    (∃ x, rows x ∧ witness (active x) (reuse x) (date x) new) →
    ∃ x, rows x ∧ witness (active x) (reuse x) (date x) old := by
  rintro ⟨x, h, hw⟩
  exact ⟨x, h, fixed_witness_monotone _ _ _ old new ordered hw⟩

theorem blank_never_witnesses (active reuse : Bool) (clock : Int) :
    ¬ witness active reuse none clock := by simp [witness]

theorem equality_witnesses (clock : Int) :
    witness true true (some clock) clock := by
  exact ⟨rfl, rfl, clock, rfl, Int.le_refl clock⟩

theorem signed_clock_telescope (old rolled new : Int) :
    new - old = (rolled - old) + (new - rolled) := by omega

theorem rearrange_adding_removing (old new common added removed : Int)
    (hold : old = common + removed) (hnew : new = common + added) :
    new - old = added - removed := by omega

theorem net_fall_can_have_addition :
    (821 : Int) - 826 = -6 + 1 ∧ (821 : Int) - 826 < 0 ∧ (0 : Int) < 1 := by decide

end FedrampReusePanel
