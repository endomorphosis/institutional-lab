import Std.Tactic

namespace BilateralOriginBalance

structure Term where
  weight : Nat
  lower : Int
  actual : Int
  upper : Int

def respects : List Term → Prop
  | [] => True
  | t :: ts => t.lower ≤ t.actual ∧ t.actual ≤ t.upper ∧ respects ts

def weighted (p : Term → Int) : List Term → Int
  | [] => 0
  | t :: ts => (t.weight : Int) * p t + weighted p ts

/-- Row-wise bounds enclose a positively weighted joint score even when
different rows attain their extrema on different feasible tables. -/
theorem outer_enclosure (terms : List Term) (h : respects terms) :
    weighted Term.lower terms ≤ weighted Term.actual terms ∧
      weighted Term.actual terms ≤ weighted Term.upper terms := by
  induction terms with
  | nil => exact ⟨Int.le_refl _, Int.le_refl _⟩
  | cons t ts ih =>
    obtain ⟨hlo, hhi, ht⟩ := h
    have hw : 0 ≤ (t.weight : Int) := by omega
    have a := Int.mul_le_mul_of_nonneg_left hlo hw
    have b := Int.mul_le_mul_of_nonneg_left hhi hw
    have rest := ih ht
    simp only [weighted]
    omega

/-- Shared fixed mass can prevent simultaneous attainment of separate optima. -/
theorem shared_total_excludes_dual_min (a b loA loB total : Int)
    (h : a+b=total) (gap : loA+loB<total) : ¬ (a=loA ∧ b=loB) := by
  omega

end BilateralOriginBalance
