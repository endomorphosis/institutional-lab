import Lean

/-! Integer-scaled per-return AGI. This is accounting, not a tax or
migration model. A common denominator permits exact rational inputs. -/
namespace MigrantIncomeMix

theorem midpoint_balance (ni no ai ao : Int) :
    (ni * ai - no * ao) + (ni * ai - no * ao) =
      (ni - no) * (ai + ao) + (ni + no) * (ai - ao) := by
  simp only [Int.sub_mul, Int.add_mul, Int.mul_add, Int.mul_sub]
  omega

theorem negative_balance_dominates_volume (volume composition net : Int)
    (negative : net < 0)
    (balance : net = volume + composition) : composition < -volume := by
  omega

end MigrantIncomeMix
