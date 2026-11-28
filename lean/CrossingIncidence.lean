import Std

namespace CrossingIncidence

/-- Adding one event and one nonevent keeps even empty-bin probabilities interior. -/
theorem smoothed_interior (events total : Nat) (h : events ≤ total) :
    0 < events + 1 ∧ events + 1 < total + 2 := by
  omega

/-- One-coordinate binary Brier, after clearing a common positive denominator.
Grouping identical probabilities preserves the individual summed loss. -/
theorem binary_count_loss (events total p scale : Int) :
    events*(scale-p)*(scale-p) + (total-events)*p*p =
      total*p*p + events*scale*(scale-2*p) := by
  simp only [Int.sub_mul, Int.mul_sub, Int.mul_assoc, Int.mul_left_comm p scale,
    Int.mul_left_comm p 2, Int.mul_left_comm scale 2,
    Int.mul_left_comm events 2, Int.mul_comm p scale]
  omega

end CrossingIncidence
