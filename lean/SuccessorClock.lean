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

/-- A common-denominator numerator with nonnegative exposure weights.
The first post-office period uses power one, even if its offset is zero. -/
def recurringWeight (p : Nat) : List (Nat × Nat) → Nat
  | [] => 0
  | (weight, offset) :: rest =>
      weight * p ^ (offset + 1) + recurringWeight p rest

/-- With fixed histories, increasing the persistence parameter cannot
decrease modeled continuing exposure. Denominators are included in the
fixed weights for this common-scale comparison. -/
theorem recurring_weight_mono {p q : Nat} (hpq : p ≤ q) (terms : List (Nat × Nat)) :
    recurringWeight p terms ≤ recurringWeight q terms := by
  induction terms with
  | nil => simp [recurringWeight]
  | cons t rest ih =>
    rcases t with ⟨w, age⟩
    exact Nat.add_le_add
      (Nat.mul_le_mul_left w (Nat.pow_le_pow_left hpq (age + 1))) ih

/-- For a survival fraction p/scale in [0,1], recurring loss of the claim
can never leave a period's expected coverage above one-time realization.
Both sides are cleared of that period's common denominator. -/
theorem per_period_le_one_time {p scale : Nat} (h : p ≤ scale) (offset : Nat) :
    p ^ (offset + 1) ≤ scale ^ offset * p := by
  rw [Nat.pow_succ]
  exact Nat.mul_le_mul_right p (Nat.pow_le_pow_left h offset)

end SuccessorClock
