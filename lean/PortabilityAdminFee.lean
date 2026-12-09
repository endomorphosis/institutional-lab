import Std

namespace PortabilityAdminFee

-- Before rounding, both caps have common denominator 5, and the factor 100000.
def numerator (origin host factor : Nat) : Nat := min (4 * origin) (5 * host) * factor

def cents (origin host factor : Nat) : Nat :=
  (numerator origin host factor + 250000) / 500000

def scheduled (eligible : Bool) (origin host factor : Nat) : Nat :=
  if eligible then cents origin host factor else 0

def observedFee (paid : Option Nat) : Option Nat := paid

theorem bounded_by_both_scaled_caps (o h p : Nat) :
    numerator o h p ≤ 4 * o * p ∧ numerator o h p ≤ 5 * h * p := by
  exact ⟨Nat.mul_le_mul_right p (Nat.min_le_left _ _),
         Nat.mul_le_mul_right p (Nat.min_le_right _ _)⟩

theorem first_day_gate (o h p : Nat) : scheduled false o h p = 0 := by rfl

theorem positive_schedule_does_not_identify_a_receipt :
    scheduled true 6059 4205 85000 = 3574 ∧ observedFee none = none ∧
    observedFee (some 0) ≠ observedFee (some 3574) := by decide

theorem transfer_cancels_but_processing_cost_does_not (fee cost : Int) :
    -fee + (fee - cost) = -cost := by omega

theorem illustrative_margin_changes_sign :
    (cents 6059 4205 88634 : Int) - 3600 = 127 ∧
    (cents 6059 4205 85634 : Int) - 3600 = 1 ∧
    (cents 6059 4205 85000 : Int) - 3600 = -26 := by decide

theorem origin_cap_and_role_asymmetry :
    cents 3000 4205 85000 = 2040 ∧ cents 4205 6059 85000 = 2859 := by decide

end PortabilityAdminFee
