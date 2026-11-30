import Std

namespace ProvisionalBallotOverlap

def lower (n reason counted : Int) : Int := max 0 (reason + counted - n)
def upper (reason counted : Int) : Int := min reason counted

-- The four cells, in order: both, reason only, counted only, and neither.
theorem feasible_iff (n reason counted both : Int) :
    (0 ≤ both ∧ 0 ≤ reason - both ∧ 0 ≤ counted - both ∧
      0 ≤ n - reason - counted + both) ↔
    lower n reason counted ≤ both ∧ both ≤ upper reason counted := by
  unfold lower upper
  omega

theorem endpoints_attainable (n reason counted : Int)
    (hr : 0 ≤ reason) (hc : 0 ≤ counted)
    (hrn : reason ≤ n) (hcn : counted ≤ n) :
    lower n reason counted ≤ upper reason counted := by
  unfold lower upper
  omega

theorem pooling_lowers_lower (n₁ r₁ c₁ n₂ r₂ c₂ : Int) :
    lower (n₁+n₂) (r₁+r₂) (c₁+c₂) ≤ lower n₁ r₁ c₁ + lower n₂ r₂ c₂ := by
  unfold lower
  omega

theorem pooling_raises_upper (r₁ c₁ r₂ c₂ : Int) :
    upper r₁ c₁ + upper r₂ c₂ ≤ upper (r₁+r₂) (c₁+c₂) := by
  unfold upper
  omega

end ProvisionalBallotOverlap
