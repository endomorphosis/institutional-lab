import CoalitionReadiness

open CoalitionReadiness

-- Independent masks with p = 2/3. Readiness 20/27 is below the cutoff.
private def independent : Mass := ⟨1, 2, 2, 2, 4, 4, 4, 8⟩
example : total independent = 27 ∧ joint independent = 20 ∧
    readyA independent = 18 ∧ readyB independent = 18 ∧ readyC independent = 18 := by
  decide
example : 4 * joint independent < 3 * total independent := by decide

-- All-or-none common availability never makes coordination automatic.
private def common : Mass := ⟨1, 0, 0, 0, 0, 0, 0, 2⟩
example : total common = 3 ∧ joint common = 2 ∧
    4 * joint common < 3 * total common := by decide

-- Exactly two ready each time crosses the same threshold in the model.
private def rotating : Mass := ⟨0, 0, 0, 0, 1, 1, 1, 0⟩
example : readyA rotating = 2 ∧ readyB rotating = 2 ∧ readyC rotating = 2 ∧
    3 * total rotating < 4 * joint rotating := by decide

-- At the boundary the weighted ruler gap is zero, not negative.
private def tie : Mass := ⟨1, 0, 0, 0, 0, 0, 0, 3⟩
example : 3 * total tie = 4 * joint tie := by decide
