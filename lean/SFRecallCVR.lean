import CA2003RecallOverlap

/-! Arithmetic of masking the observed joint table to published margins.
These proofs verify integer implications, not the authenticity of ballots,
the parser, voter motivations, or a regime comparison. -/
namespace SFRecallCVR

/-- If the lower overlap endpoint is the sum of margins minus the
envelope, the exact excess over it is the neither cell. -/
theorem excess_over_positive_lower (n a b both aOnly bOnly neither : Int)
    (ha : both + aOnly = a) (hb : both + bOnly = b)
    (hn : both + aOnly + bOnly + neither = n)
    (hp : 0 ≤ a + b - n) :
    both - ProvisionalBallotOverlap.lower n a b = neither := by
  unfold ProvisionalBallotOverlap.lower
  omega

/-- A majority in the overlap is forced when the complement of the first
margin could not supply even half of the second. -/
theorem strict_majority_from_margins (n a b both aOnly bOnly neither : Int)
    (ha : both + aOnly = a) (hb : both + bOnly = b)
    (hn : both + aOnly + bOnly + neither = n) (hz : 0 ≤ neither)
    (hp : 2 * (n - a) < b) : b < 2 * both := by
  omega

theorem pooled_majority_named_not_forced :
    125438 < 2 * ProvisionalBallotOverlap.lower 341055 292744 125438 ∧
    ProvisionalBallotOverlap.lower 341055 292744 26434 = 0 ∧
    ProvisionalBallotOverlap.lower 341055 292744 26285 = 0 := by
  decide

/-- Supplied counts can be close overall while the shares voting No among their
respective voters lie on opposite sides of one half. -/
theorem contrasting_observed_majorities :
    26434 - 26285 = (149 : Int) ∧
    26434 < 2 * 24702 ∧ 2 * 567 < 26285 := by
  decide

theorem observed_excess_and_exact_table :
    80755 - ProvisionalBallotOverlap.lower 341055 292744 125438 = 3628 ∧
    80755 + 211989 = (292744 : Int) ∧
    80755 + 44683 = (125438 : Int) ∧
    80755 + 211989 + 44683 + 3628 = (341055 : Int) := by
  decide

end SFRecallCVR
