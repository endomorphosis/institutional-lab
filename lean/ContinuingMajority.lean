import Std.Tactic

/-! Strict majority over a supplied continuing count; this does not
encode candidate elimination, transfer rules, or an election law. -/
namespace ContinuingMajority

def threshold (active : Int) : Int := active / 2 + 1

def margin (votes active : Int) : Int := votes - threshold active

theorem strict_majority_iff (votes active : Int) :
    votes ≥ threshold active ↔ 2 * votes > active := by
  unfold threshold
  omega

theorem moving_threshold (active inactive : Int) (h : 0 ≤ inactive) :
    threshold (active - inactive) ≤ threshold active := by
  unfold threshold
  omega

/-- Separate changes to a candidate's support from changes to the
minimum count needed to pass the strict-majority test. -/
theorem gap_accounting (v0 v1 a0 a1 : Int) :
    margin v1 a1 - margin v0 a0 =
      (v1 - v0) + (threshold a0 - threshold a1) := by
  unfold margin
  omega

/-- On held observed votes, a continuing majority can fail a strict
majority of the original active denominator. This is not a rerun of a
different voting rule. -/
theorem fixed_shortfall_iff (v a0 a1 : Int) :
    (0 ≤ margin v a1 ∧ margin v a0 < 0) ↔ a1 < 2 * v ∧ 2 * v ≤ a0 := by
  simp only [margin]
  unfold threshold
  omega

end ContinuingMajority
