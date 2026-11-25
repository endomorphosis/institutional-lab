import Std.Tactic

namespace InformativeAuditSilence

/-- Strict posterior threshold from unnormalized action masses.
    Interpret only when their sum and the threshold denominator are positive. -/
def above (lawful split numerator denominator : Int) : Prop :=
  numerator * (lawful + split) < denominator * split

instance (lawful split numerator denominator : Int) :
    Decidable (above lawful split numerator denominator) := by
  unfold above
  infer_instance

theorem aboveHalfIffMoreSplit (lawful split : Int) :
    above lawful split 1 2 ↔ lawful < split := by
  unfold above
  omega

theorem equalSilencePreservesPrior (lawfulWeight splitWeight numerator denominator likelihood : Int)
    (positive : 0 < likelihood) :
    above (lawfulWeight * likelihood) (splitWeight * likelihood) numerator denominator ↔
      above lawfulWeight splitWeight numerator denominator := by
  unfold above
  rw [← Int.add_mul, ← Int.mul_assoc, ← Int.mul_assoc]
  constructor
  · intro strict
    by_cases hlt : numerator * (lawfulWeight + splitWeight) < denominator * splitWeight
    · exact hlt
    · have le := Int.mul_le_mul_of_nonneg_right (Int.not_lt.mp hlt)
        (Int.le_of_lt positive)
      omega
  · intro strict
    exact Int.mul_lt_mul_of_pos_right strict positive

/-- Silence mass relative to the square of the common denominator. -/
def unreleased (den adverse releaseA releaseF : Int) : Int :=
  den * den - (adverse * releaseA + (den - adverse) * releaseF)

theorem silenceDisclosureGap (den lawful split releaseA releaseF : Int) :
    unreleased den split releaseA releaseF - unreleased den lawful releaseA releaseF =
      (split - lawful) * (releaseF - releaseA) := by
  simp only [unreleased, Int.sub_mul, Int.mul_sub]
  omega

theorem thresholdBand (n d : Int) (hlo : d ≤ 2 * n)
    (hhi : 31 * n < 19 * d) :
    ¬ above 620 620 n d ∧ above 480 760 n d := by
  simp only [above]
  omega

-- Both rules have public-report probability 1/2 under equal prior.
-- All likelihood numerators are relative to common denominator 1240.
theorem matchedCoverage :
    (31 + 589 + 248 + 372 : Int) = 1240 ∧ (0 + 760 + 0 + 480 : Int) = 1240 := by
  decide

/-- Source loses stake when residents actually settle; each likelihood is
    already the mass of the observations inducing those settlements. -/
def scaledAdvantage (gain stake l f : Int) : Int := gain - stake * (f - l)

theorem positiveContrastIsNecessary (gain stake l f : Int)
    (g : 0 ≤ gain) (s : 0 ≤ stake) (h : f ≤ l) :
    0 ≤ scaledAdvantage gain stake l f := by
  have m := Int.mul_nonpos_of_nonneg_of_nonpos s (show f - l ≤ 0 by omega)
  unfold scaledAdvantage
  omega

theorem fixedPriorReversal :
    0 < scaledAdvantage 992 4 31 248 ∧ scaledAdvantage 992 4 480 760 < 0 := by
  decide

end InformativeAuditSilence
