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

/-- Changing only coverage of code zero is a paired difference; the same
baseline and family contribution cancel under a common completion. -/
theorem paired_cover_increment (base familyShare otherShare family other : Int) :
    (base + familyShare*family + otherShare*other) -
      (base + familyShare*family) = otherShare*other := by
  omega

/-- A common ordered completion for each discounted exposure coordinate
bounds the total for any two nonnegative sensitivity shares. -/
theorem two_coverage_bounds (bLo b bHi fLo f fHi oLo o oHi sf so : Int)
    (hbLo : bLo ≤ b) (hbHi : b ≤ bHi) (hfLo : fLo ≤ f) (hfHi : f ≤ fHi)
    (hoLo : oLo ≤ o) (hoHi : o ≤ oHi) (hsf : 0 ≤ sf) (hso : 0 ≤ so) :
    bLo + sf*fLo + so*oLo ≤ b + sf*f + so*o ∧
      b + sf*f + so*o ≤ bHi + sf*fHi + so*oHi := by
  have hfl := Int.mul_le_mul_of_nonneg_left hfLo hsf
  have hfh := Int.mul_le_mul_of_nonneg_left hfHi hsf
  have hol := Int.mul_le_mul_of_nonneg_left hoLo hso
  have hoh := Int.mul_le_mul_of_nonneg_left hoHi hso
  omega

end SuccessorClock
