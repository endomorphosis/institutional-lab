import Std

namespace BallotPartialInformation

/-- The advantage of optimal contingent action on two subcells is no
    smaller than optimizing over their union. The input terms are gains
    already weighted by the subcells' masses. -/
theorem split_weakly_improves (a b : Int) :
    max 0 (a + b) ≤ max 0 a + max 0 b := by
  simp only [Int.max_def]
  split <;> split <;> split <;> omega

/-- Either one-bit grouping is a coarsening of the four paired results. -/
theorem two_bit_bounds (a b c d : Int) :
    (max 0 (a + b + c + d) ≤ max 0 (a + b) + max 0 (c + d)) ∧
    (max 0 (a + b) + max 0 (c + d) ≤
      max 0 a + max 0 b + max 0 c + max 0 d) ∧
    (max 0 (a + b + c + d) ≤ max 0 (a + c) + max 0 (b + d)) ∧
    (max 0 (a + c) + max 0 (b + d) ≤
      max 0 a + max 0 b + max 0 c + max 0 d) := by
  have hRow : a + b + c + d = (a + b) + (c + d) := by omega
  have hCol : a + b + c + d = (a + c) + (b + d) := by omega
  refine ⟨?_, ?_, ?_, ?_⟩
  · rw [hRow]
    exact split_weakly_improves _ _
  · have h1 := split_weakly_improves a b
    have h2 := split_weakly_improves c d
    omega
  · rw [hCol]
    exact split_weakly_improves _ _
  · have h1 := split_weakly_improves a c
    have h2 := split_weakly_improves b d
    omega

end BallotPartialInformation
