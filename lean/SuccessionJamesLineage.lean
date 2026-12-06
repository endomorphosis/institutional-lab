import Std

/-! Conditional date, coarsening and matched-score arithmetic. -/
namespace SuccessionJamesLineage

inductive Crown | england | scotland
  deriving DecidableEq

inductive LegalDescription | abdication | forfeiture
  deriving DecidableEq

def annualDepositionFlag : LegalDescription → Bool
  | .abdication => true
  | .forfeiture => true

def milestoneObserved (claim query : Crown) (eventDay cutoff : Nat) : Prop :=
  claim = query ∧ eventDay ≤ cutoff

theorem same_binary_does_not_identify_legal_description :
    ∃ a b : LegalDescription, a ≠ b ∧ annualDepositionFlag a = annualDepositionFlag b := by
  exact ⟨.abdication, .forfeiture, by decide, rfl⟩

theorem cannot_borrow_milestone_from_other_crown (eventDay cutoff : Nat) :
    ¬ milestoneObserved .england .scotland eventDay cutoff := by
  intro h
  exact (by decide : Crown.england ≠ Crown.scotland) h.1

theorem document_cutoff_keeps_later_milestone_unobserved
    (c : Crown) (early cutoff late : Nat) (he : early ≤ cutoff) (hl : cutoff < late) :
    milestoneObserved c c early cutoff ∧ ¬ milestoneObserved c c late cutoff := by
  refine ⟨⟨rfl,he⟩,?_⟩
  intro h
  have hh := h.2
  omega

theorem acceptances_same_year_distinct_cutoffs :
    milestoneObserved .england .england 44 44 ∧
    ¬ milestoneObserved .scotland .scotland 131 44 := by
  constructor
  · exact ⟨rfl,by decide⟩
  · intro h
    exact (by decide : ¬ (131 : Nat) ≤ 44) h.2

-- Values are totals in a common integer scale; n is the retained count.
theorem deleting_two_negative_relative_scores_raises_mean
    (n kept removed : Int) (h : n * removed < 2 * kept) :
    n * (kept + removed) < (n + 2) * kept := by
  rw [Int.mul_add,Int.add_mul]
  omega

end SuccessionJamesLineage
