import CA2003RecallOverlap
open CA2003RecallOverlap

private def c₁ : County := ⟨10, 9, 8⟩
private def c₂ : County := ⟨10, 1, 2⟩

-- Stratification can tighten either or both sides without matching ballots.
example : (pooled [c₁, c₂]).lower = 0 ∧ sumLower [c₁, c₂] = 7 ∧
    sumUpper [c₁, c₂] = 9 ∧ (pooled [c₁, c₂]).upper = 10 := by decide

example : c₁.lower = 7 ∧ c₁.upper = 8 ∧
    c₁.winner-c₁.upper = 0 ∧ c₁.winner-c₁.lower = 1 := by decide
