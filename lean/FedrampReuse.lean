import Std
namespace FedrampReuse

-- Group keys are already classified; blank-only uncertainty is independent
-- for the bookkeeping bound, not a claim about actual authorizations.
def plausible (definite unresolved observed : Nat) : Prop :=
  ∃ fill : Nat, fill ≤ unresolved ∧ observed = definite+fill

theorem completion_iff (definite unresolved observed : Nat) :
    plausible definite unresolved observed ↔
      definite ≤ observed ∧ observed ≤ definite+unresolved := by
  constructor
  · intro ⟨fill, bound, eq⟩
    omega
  · intro ⟨low, high⟩
    exact ⟨observed-definite, by omega, by omega⟩

theorem lower_attained (definite unresolved : Nat) :
    plausible definite unresolved definite :=
  ⟨0, Nat.zero_le _, by omega⟩

theorem upper_attained (definite unresolved : Nat) :
    plausible definite unresolved (definite+unresolved) :=
  ⟨unresolved, Nat.le_refl _, rfl⟩

theorem unknown_widens_upper (definite old new : Nat) (h : old ≤ new) :
    definite+old ≤ definite+new := by
  omega

theorem earlier_only_never_in_upper (definite unresolved earlierOnly : Nat) :
    (definite+unresolved+earlierOnly)-(definite+unresolved)=earlierOnly := by
  omega

theorem setting_all_blanks_earlier_keeps_definite (definite : Nat) :
    ∀ x, plausible definite 0 x → x=definite := by
  intro x h
  have b := (completion_iff definite 0 x).mp h
  omega

theorem witness_may_not_count_all_keys (definite unresolved earlierOnly x : Nat)
    (someEarlier : 0 < earlierOnly) (h : plausible definite unresolved x) :
    x < definite+unresolved+earlierOnly := by
  have b := (completion_iff definite unresolved x).mp h
  omega

end FedrampReuse
