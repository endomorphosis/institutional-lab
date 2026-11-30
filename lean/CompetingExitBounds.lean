import Std

namespace CompetingExitBounds

def bracket (xs : List Int) (lo hi : Int) : Prop :=
  ∀ x ∈ xs, lo ≤ x ∧ x ≤ hi

theorem restriction (small big : List Int) (lo hi : Int)
    (contains : ∀ x ∈ small, x ∈ big) (h : bracket big lo hi) :
    bracket small lo hi := by
  intro x hx
  exact h x (contains x hx)

/-- The same label yields a single signed score gap per row, already put on
a common integer scale. Lower and upper endpoint witnesses are separate. -/
inductive Completion : List (List Int) → List Int → Prop where
  | nil : Completion [] []
  | cons {row rows x xs} : x ∈ row → Completion rows xs → Completion (row :: rows) (x :: xs)

inductive RowBounds : List (List Int) → List Int → List Int → Prop where
  | nil : RowBounds [] [] []
  | cons {row rows lo hi ls hs} :
      bracket row lo hi → RowBounds rows ls hs → RowBounds (row :: rows) (lo :: ls) (hi :: hs)

theorem sum_bounds {rows ls hs} (h : RowBounds rows ls hs) :
    ∀ {xs}, Completion rows xs → ls.sum ≤ xs.sum ∧ xs.sum ≤ hs.sum := by
  induction h with
  | nil =>
      intro xs done
      cases done
      simp
  | cons one _ ih =>
      intro xs done
      cases done with
      | cons member tail =>
          have hx := one _ member
          have hs := ih tail
          simp only [List.sum_cons]
          omega

theorem endpoints_attained {rows ls hs} (bounds : RowBounds rows ls hs)
    (lower : Completion rows ls) (upper : Completion rows hs) :
    (∀ xs, Completion rows xs → ls.sum ≤ xs.sum ∧ xs.sum ≤ hs.sum) ∧
    (∃ xs, Completion rows xs ∧ xs.sum = ls.sum) ∧
    (∃ xs, Completion rows xs ∧ xs.sum = hs.sum) := by
  exact ⟨fun _ h => sum_bounds bounds h, ⟨ls, lower, rfl⟩, ⟨hs, upper, rfl⟩⟩

end CompetingExitBounds
