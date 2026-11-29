import Std

/-! Exact decision boundary for absolute errors of ordered predictions.
Integers can represent rational inputs after one common positive scaling.
This theorem has no probabilistic assumptions. -/
namespace MobilityMidpoint

def distance (y x : Int) : Int :=
  if y < x then x - y else y - x

theorem middle_strictly_closest (a b c y : Int) (hab : a < b) (hbc : b < c) :
    (distance y b < distance y a ∧ distance y b < distance y c) ↔
      (a + b < 2 * y ∧ 2 * y < b + c) := by
  unfold distance
  split <;> split <;> split <;> omega

end MobilityMidpoint
