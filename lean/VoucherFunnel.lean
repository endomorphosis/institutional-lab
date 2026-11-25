import Std

namespace VoucherFunnel

/-- An evaluated cohort, its approved subset and its observed housed subset. -/
structure Counts where
  evaluated : Nat
  approved : Nat
  housed : Nat
  evaluated_pos : 0 < evaluated
  nested_approval : approved ≤ evaluated
  nested_placement : housed ≤ approved

/-- Denominator-free form of the nested stage identity. A proper conditional
    ratio additionally requires positive approvals. No independence premise. -/
theorem nested_stage_product (c : Counts) :
    (c.approved * c.housed) * c.evaluated =
      c.housed * (c.evaluated * c.approved) := by
  ac_rfl

/-- At fixed approval, any downstream improvement remains below the approval
    ceiling, expressed against a target fraction with positive denominator. -/
theorem fixed_approval_ceiling (c : Counts) (targetNum targetDen : Nat)
    (h : c.approved * targetDen < targetNum * c.evaluated) :
    c.housed * targetDen < targetNum * c.evaluated := by
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right targetDen c.nested_placement) h

def orange : Counts := ⟨1491, 999, 721, by decide, by decide, by decide⟩
def riverside : Counts := ⟨15487, 2125, 1532, by decide, by decide, by decide⟩

/-- Any Riverside improvement that keeps its approval count fixed falls short
    of Orange's observed rate, even if all Riverside approvals become housed. -/
theorem riverside_cannot_close_at_fixed_approval (housed : Nat)
    (h : housed ≤ riverside.approved) :
    housed * orange.evaluated < orange.housed * riverside.evaluated := by
  let scenario : Counts := { riverside with housed := housed, nested_placement := h }
  exact fixed_approval_ceiling scenario orange.housed orange.evaluated (by change 2125 * 1491 < 721 * 15487; decide)

end VoucherFunnel
