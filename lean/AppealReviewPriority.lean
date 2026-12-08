import Std.Tactic

namespace AppealReviewPriority

/-- B's slot time is 1 if A has priority and 0 otherwise. -/
def bSlot (aFirst : Bool) : Nat := if aFirst then 1 else 0

theorem inclusive_b_slot (deadline : Nat) :
    bSlot false ≤ deadline ∧ (bSlot true ≤ deadline ↔ 1 ≤ deadline) := by
  simp [bSlot]

/-- A gains the ability to select realized relief or a live alternative. -/
theorem early_a_strict_option_value (n p : Int) (hp : 0 < p) (hpn : p < n) :
    4*n < 8*p + 4*(n-p) ∧ 8*p < 8*p + 4*(n-p) := by omega

def privateMargin (g a b x ra rb loss : Int) : Int :=
  g - a*ra - b*rb - x*loss

/-- If A would exit as second, giving A the first slot substitutes A
    remedies for A exits; some B remedies can be lost separately. -/
theorem late_exit_margin_shift (g n p bEarly bLate ra rb loss : Int) :
    privateMargin g p bLate (n-p) ra rb loss - privateMargin g 0 bEarly n ra rb loss
      = p*(loss-ra) + (bEarly-bLate)*rb := by
  simp only [privateMargin, Int.zero_mul, Int.sub_mul, Int.mul_sub]
  omega

/-- If A waits as second, A's local remedy mass is unchanged; first slot
    creates fallback exits on failure and can remove timely B remedies. -/
theorem late_wait_margin_shift (g n p bEarly bLate ra rb loss : Int) :
    privateMargin g p bLate (n-p) ra rb loss - privateMargin g p bEarly 0 ra rb loss
      = (bEarly-bLate)*rb - (n-p)*loss := by
  simp only [privateMargin, Int.zero_mul, Int.sub_mul]
  omega

/-- Under B-first with A waiting, double nonrelief has the neither
    potential-success mass. Matched marginals need not fix that mass. -/
theorem joint_exposure_shift (n a b j1 j2 : Int) :
    (n-a-b+j2) - (n-a-b+j1) = j2-j1 := by omega

end AppealReviewPriority
