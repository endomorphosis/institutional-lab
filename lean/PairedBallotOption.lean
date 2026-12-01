import Std.Tactic

namespace PairedBallotOption

def alwaysSum (n00 n01 n10 n11 gain loss : Int) : Int :=
  n00 * gain + n01 * (gain - loss) + n10 * (gain + loss) + n11 * gain

def informedSum (n00 n01 n10 n11 gain loss : Int) : Int :=
  n00 * max 0 gain + n01 * max 0 (gain - loss) +
    n10 * max 0 (gain + loss) + n11 * max 0 gain

/-- Multiplicity-scaled option payoff for a known paired recall result
    relative to compliance. The only clipped cell is diversion-only removal. -/
theorem clipping_premium (n00 n01 n10 n11 gain loss : Int)
    (hg : 0 ≤ gain) (hl : gain ≤ loss) :
    informedSum n00 n01 n10 n11 gain loss =
      alwaysSum n00 n01 n10 n11 gain loss + n01 * (loss - gain) := by
  unfold informedSum alwaysSum
  rw [Int.max_eq_right hg, Int.max_eq_left (by omega : gain - loss ≤ 0),
    Int.max_eq_right (by omega : 0 ≤ gain + loss), Int.mul_zero]
  simp only [Int.mul_sub]
  omega

/-- Equal marginal removal counts force the same always-divert aggregate,
    regardless of the number of rosters in each discordant cell. -/
theorem equal_margins_cancel (n00 n01 n10 n11 gain loss : Int)
    (h : n01 + n11 = n10 + n11) :
    alwaysSum n00 n01 n10 n11 gain loss = (n00 + n01 + n10 + n11) * gain := by
  have hs : n01 = n10 := by omega
  unfold alwaysSum
  simp [hs, Int.add_mul, Int.mul_add, Int.mul_sub]
  omega

/-- With equal margins, a diversion-only removal occupies both a diversion
    removal slot and a compliance non-removal slot. -/
theorem discordance_cap (n00 n01 n10 n11 : Nat)
    (h : n01 + n11 = n10 + n11) :
    n01 ≤ min (n01 + n11) (n00 + n10) := by
  simp only [Nat.le_min]
  omega

end PairedBallotOption
