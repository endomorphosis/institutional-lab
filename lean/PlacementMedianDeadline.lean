import Std

namespace PlacementMedianDeadline

/-- Under the usual even-sample convention, the upper central duration
    cannot exceed twice the median when waits are nonnegative. -/
theorem upper_midpoint_by_deadline (lower upper twiceMedian deadline : Int)
    (nonnegative : 0 ≤ lower) (midpoint : lower + upper = twiceMedian)
    (long_enough : twiceMedian ≤ deadline) : upper ≤ deadline := by
  omega

/-- A nonnegative lower rank also forces the lower central duration to
    finish when the deadline reaches the median (using a doubled scale). -/
theorem lower_midpoint_by_deadline (lower upper twiceMedian deadline : Int)
    (sorted : lower ≤ upper) (midpoint : lower + upper = twiceMedian)
    (long_enough : twiceMedian ≤ 2 * deadline) : lower ≤ deadline := by
  omega

/-- If the upper central rank is timely, the count exceeds half by one;
    the rank premise is supplied by duration order, not inferred from data. -/
theorem upper_middle_rank_count (half timely : Int)
    (rank : half < timely) : half + 1 ≤ timely := by omega

end PlacementMedianDeadline
