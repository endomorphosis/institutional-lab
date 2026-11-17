import CompositionBounds
open CompositionBounds

-- Empty populations and zero range.
example : score [] ≤ score [] + mass [] * 0 ∧
    score [] ≤ score [] + mass [] * 0 :=
  balanced_score_difference [] [] 0 (by simp [Bounded]) (by simp [Bounded]) rfl

-- Saturation of the positive directed bound, with multiple cells.
example : score [(2, 7), (3, 7)] ≤ score [(5, 0)] + mass [(2, 7), (3, 7)] * 7 ∧
    score [(5, 0)] ≤ score [(2, 7), (3, 7)] + mass [(2, 7), (3, 7)] * 7 :=
  balanced_score_difference [(2, 7), (3, 7)] [(5, 0)] 7
    (by simp [Bounded]) (by simp [Bounded]) (by decide)
example : score [(2, 7), (3, 7)] = score [(5, 0)] + 5 * 7 := by decide

-- Saturation in the opposite direction.
example : score [(5, 0)] ≤ score [(2, 7), (3, 7)] + mass [(5, 0)] * 7 ∧
    score [(2, 7), (3, 7)] ≤ score [(5, 0)] + mass [(5, 0)] * 7 :=
  balanced_score_difference [(5, 0)] [(2, 7), (3, 7)] 7
    (by simp [Bounded]) (by simp [Bounded]) (by decide)

-- A non-extreme interior case, including a zero-weight cell.
example : score [(0, 9), (2, 3)] ≤ mass [(0, 9), (2, 3)] * 9 :=
  score_le_mass_mul [(0, 9), (2, 3)] 9 (by simp [Bounded])

-- Range and balance hypotheses cannot simply be discarded.
example : ¬ score [(2, 8)] ≤ mass [(2, 8)] * 7 := by decide
example : ¬ score [(3, 7)] ≤ score [(2, 0)] + mass [(2, 0)] * 7 := by decide
