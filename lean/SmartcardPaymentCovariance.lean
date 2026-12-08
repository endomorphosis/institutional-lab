import Std.Tactic

namespace SmartcardPaymentCovariance

/-- An arithmetic consequence of two equally measured differences,
not a formalization of a statistical estimator. -/
theorem matched_gap_change (o0 o1 r0 r1 g0 g1 : Int)
    (h0 : g0 = o0-r0) (h1 : g1 = o1-r1) :
    g1-g0 = (o1-o0)-(r1-r0) := by omega

theorem positive_covariance_iff (vo vr vg twiceCov : Int)
    (h : vg = vo+vr-twiceCov) : 0 < twiceCov ↔ vg < vo+vr := by omega

/-- Use half-rupee SE ticks, covering the whole registered display box. -/
theorem nregs_rounding_positive (a b d : Nat)
    (ha : 23 ≤ a) (hb : 31 ≤ b) (hd : d ≤ 27) : d*d < a*a+b*b := by
  have xa := Nat.mul_le_mul ha ha
  have xb := Nat.mul_le_mul hb hb
  have xd := Nat.mul_le_mul hd hd
  omega

/-- Use twentieth-rupee SE ticks. -/
theorem ssp_rounding_positive (a b d : Nat)
    (ha : 105 ≤ a) (hb : 117 ≤ b) (hd : d ≤ 79) : d*d < a*a+b*b := by
  have xa := Nat.mul_le_mul ha ha
  have xb := Nat.mul_le_mul hb hb
  have xd := Nat.mul_le_mul hd hd
  omega

theorem nregs_printed_center : (12*12+16*16-13*13 : Int) = 231 := by decide

end SmartcardPaymentCovariance
