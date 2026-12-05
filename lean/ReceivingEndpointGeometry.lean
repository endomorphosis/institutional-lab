import Lean

namespace ReceivingEndpointGeometry

def originPart (origin closing roomy : Fin 3) : Nat :=
  if origin ≠ closing ∧ origin = roomy then 1 else 0

def destinationPart (origin closing roomy : Fin 3) : Nat :=
  if origin ≠ closing ∧ closing = roomy then 1 else 0

def otherPart (origin closing roomy : Fin 3) : Nat :=
  if origin ≠ closing ∧ origin ≠ roomy ∧ closing ≠ roomy then 1 else 0

/-- For a distinct live endpoint exactly one class carries its unit mass. -/
theorem partition (origin closing roomy : Fin 3) :
    originPart origin closing roomy + destinationPart origin closing roomy +
      otherPart origin closing roomy = if origin ≠ closing then 1 else 0 := by
  by_cases same : origin = closing
  · simp [originPart, destinationPart, otherPart, same]
  · by_cases h : origin = roomy
    · have hc : closing ≠ roomy := fun hc => same (h.trans hc.symm)
      simp [originPart, destinationPart, otherPart, same, h, hc]
    · by_cases hc : closing = roomy <;>
        simp [originPart, destinationPart, otherPart, same, h, hc]

def rotatingSum (indicator : Fin 3 → Nat) : Nat :=
  indicator 0 + indicator 1 + indicator 2

/-- A fixed distinct route enters each bin once across all three uniform labels. -/
theorem uniform_balance :
    ∀ origin closing : Fin 3, origin ≠ closing →
      rotatingSum (originPart origin closing) = 1 ∧
      rotatingSum (destinationPart origin closing) = 1 ∧
      rotatingSum (otherPart origin closing) = 1 := by
  decide

/-- Common-denominator arithmetic; the inputs can already be exit/arm deltas. -/
theorem comparator_adds (nO nD nX cO cD cX : Int) :
    (nO + nD + nX) - (cO + cD + cX) =
      (nO - cO) + (nD - cD) + (nX - cX) := by
  omega

end ReceivingEndpointGeometry
