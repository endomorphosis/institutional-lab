import Std

namespace SuccessorClock

/-- A nonnegative retained stake cannot reduce the payoff loss when it
persists to a more costly endpoint. The endpoint values are already
discounted and expressed in a common integer scale. -/
theorem shorter_stake_le (baseline share start shorter longer : Int)
    (hs : 0 ≤ share) (ht : shorter ≤ longer) :
    baseline + share * (shorter-start) ≤ baseline + share * (longer-start) := by
  have h : shorter-start ≤ longer-start := by omega
  have scaled := Int.mul_le_mul_of_nonneg_left h hs
  omega

/-- Calendar bins are inclusive. In a shared boundary year, the joint
count adds only the successor bins after the first reign's last year. -/
theorem shared_year_count (first boundary last : Nat)
    (a : first ≤ boundary) (b : boundary ≤ last) :
    (boundary-first+1)+(last-boundary) = last-first+1 := by omega

end SuccessorClock
