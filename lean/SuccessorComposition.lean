import Std.Tactic

/-! Exact integer-scaled mixtures of two population means. The means
are supplied quantities; this does not verify how they were estimated. -/
namespace SuccessorComposition

/-- Common denominator scale; step is the weight on the polity mean. -/
def mixed (scale step accession polity : Int) : Int :=
  (scale - step) * accession + step * polity

/-- If accession is nonpositive and polity is positive, the exact strict
crossing is step/scale > -accession/(polity-accession). The formula
is expressed without division and distinguishes a tie. -/
theorem strict_crossing (scale step accession polity : Int) :
    0 < mixed scale step accession polity ↔
      scale * (-accession) < step * (polity - accession) := by
  simp only [mixed, Int.sub_mul, Int.mul_sub, Int.mul_neg]
  omega

theorem tie_crossing (scale step accession polity : Int) :
    mixed scale step accession polity = 0 ↔
      scale * (-accession) = step * (polity - accession) := by
  simp only [mixed, Int.sub_mul, Int.mul_sub, Int.mul_neg]
  omega

/-- When both means are strictly positive, any normalized nonnegative
mix with positive denominator is strictly positive. -/
theorem positive_mix (scale step accession polity : Int) (hs : 0 < scale)
    (hstep : 0 ≤ step) (hcap : step ≤ scale) (ha : 0 < accession)
    (hp : 0 < polity) : 0 < mixed scale step accession polity := by
  unfold mixed
  have h1 := Int.mul_nonneg (show 0 ≤ scale - step by omega) (show 0 ≤ accession by omega)
  have h2 := Int.mul_nonneg hstep (show 0 ≤ polity by omega)
  by_cases h : 0 < step
  · have h3 := Int.mul_pos h hp
    omega
  · have h3 := Int.mul_pos (show 0 < scale - step by omega) ha
    omega

end SuccessorComposition
