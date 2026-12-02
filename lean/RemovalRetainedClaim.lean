import Std

/-! Integer weight scale for an expected-utility slice. Stay and replacement
values include any realized private continuation cash. The office rent is
only in the stay value. No theorem says when removal or payout occurs. -/
namespace RemovalRetainedClaim

def weighted (den replaced stayVal replacedVal : Int) : Int :=
  (den - replaced) * stayVal + replaced * replacedVal

def gap (den pC pD gain cStay cRemoved dStay dRemoved : Int) : Int :=
  den * gain + weighted den pD dStay dRemoved -
    weighted den pC cStay cRemoved

/-- Raising realized replacement after diversion changes its gap by the
newly shifted weight times the diverted branch's replacement premium. -/
theorem diversion_replacement_delta (n pC p q g cs cr ds dr : Int) :
    gap n pC q g cs cr ds dr - gap n pC p g cs cr ds dr =
      (q - p) * (dr - ds) := by
  simp only [gap, weighted, Int.sub_mul, Int.mul_sub]
  omega

/-- Control: raising realized replacement after compliance moves the gap in
the opposite direction of that branch's own replacement premium. -/
theorem compliance_replacement_delta (n p q pD g cs cr ds dr : Int) :
    gap n q pD g cs cr ds dr - gap n p pD g cs cr ds dr =
      (q - p) * (cs - cr) := by
  simp only [gap, weighted, Int.sub_mul, Int.mul_sub]
  omega

/-- A real increase in replacement probability favors diversion exactly
when replacement pays more than staying on that branch. -/
theorem strict_increase_iff (n pC p q g cs cr ds dr : Int) (more : p < q) :
    gap n pC p g cs cr ds dr < gap n pC q g cs cr ds dr ↔ ds < dr := by
  have slope := diversion_replacement_delta n pC p q g cs cr ds dr
  constructor
  · intro increased
    by_cases h : ds < dr
    · exact h
    · have nonpos := Int.mul_nonpos_of_nonneg_of_nonpos
        (show 0 ≤ q - p by omega) (show dr - ds ≤ 0 by omega)
      omega
  · intro premium
    have pos := Int.mul_pos (show 0 < q - p by omega) (show 0 < dr - ds by omega)
    omega

/-- With no removal after restraint, if even both diversion endpoints
lose to the restraint stay value, every feasible mixture does too. -/
theorem both_endpoints_restrain (n p g cs cr ds dr : Int)
    (hn : 0 < n) (hp : 0 ≤ p) (hl : p ≤ n)
    (stayLoses : g + ds < cs) (removedLoses : g + dr < cs) :
    gap n 0 p g cs cr ds dr < 0 := by
  have hstay := Int.mul_nonneg (show 0 ≤ n - p by omega)
    (show 0 ≤ cs - g - ds - 1 by omega)
  have hremoved := Int.mul_nonneg hp
    (show 0 ≤ cs - g - dr - 1 by omega)
  simp only [Int.sub_mul, Int.mul_sub, Int.mul_one] at hstay hremoved
  simp only [gap, weighted, Int.sub_zero, Int.zero_mul, Int.add_zero, Int.sub_mul]
  omega

end RemovalRetainedClaim
