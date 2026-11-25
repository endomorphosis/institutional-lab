import SharedReceiptStake

namespace RetainedOwnership

/-- Scale expected loss by the probability and ownership denominators.
    Removal extinguishes the office fraction, not the retained title. -/
def scaledLoss (den kept stake shift removed exited joint : Int) : Int :=
  (den - kept) * SharedReceiptStake.loss stake shift removed exited joint +
    kept * (shift * exited)

theorem officesAndTitles (den kept stake shift removed exited joint : Int) :
    scaledLoss den kept stake shift removed exited joint =
      (den - kept) * (stake * removed) + den * (shift * exited) -
        (den - kept) * (shift * joint) := by
  simp only [scaledLoss, SharedReceiptStake.loss, Int.mul_sub, Int.mul_add, Int.sub_mul]
  omega

theorem fullTitleIndependentOfRemoval (den stake shift removed exited joint : Int) :
    scaledLoss den den stake shift removed exited joint = den * (shift * exited) := by
  simp [scaledLoss]

theorem orderedRetention (den k₁ k₂ officeContrast titleContrast : Int) (h : k₁ ≤ k₂) :
    (den - k₂) * officeContrast + k₂ * titleContrast -
        ((den - k₁) * officeContrast + k₁ * titleContrast) =
      (k₂ - k₁) * (titleContrast - officeContrast) ∧
    (0 ≤ titleContrast - officeContrast →
      (den - k₁) * officeContrast + k₁ * titleContrast ≤
        (den - k₂) * officeContrast + k₂ * titleContrast) := by
  have he : (den - k₂) * officeContrast + k₂ * titleContrast -
        ((den - k₁) * officeContrast + k₁ * titleContrast) =
      (k₂ - k₁) * (titleContrast - officeContrast) := by
    simp only [Int.sub_mul, Int.mul_sub]
    omega
  constructor
  · exact he
  · intro hdiff
    have hn := Int.mul_nonneg (show 0 ≤ k₂ - k₁ by omega) hdiff
    omega

-- Twenty equally weighted events, gain 5/2, stake and exit shift 4.
def exampleAdvantage (den kept jLawful jFragmented : Int) : Int :=
  50 * den - (scaledLoss den kept 4 4 8 8 jFragmented -
    scaledLoss den kept 4 4 1 1 jLawful)

theorem exampleAffine (den kept jLawful jFragmented : Int) :
    exampleAdvantage den kept jLawful jFragmented =
      22 * den - (den - kept) * (28 - 4 * (jFragmented - jLawful)) := by
  unfold exampleAdvantage
  rw [officesAndTitles, officesAndTitles]
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_assoc]
  omega

theorem exampleThresholds (den kept : Int) :
    (exampleAdvantage den kept 0 0 < 0 ↔ 14 * kept < 3 * den) ∧
    (exampleAdvantage den kept 1 0 < 0 ↔ 16 * kept < 5 * den) := by
  rw [exampleAffine, exampleAffine]
  simp only [Int.sub_zero, Int.mul_zero]
  constructor <;> omega

theorem exampleSharpBounds (den kept jLawful jFragmented : Int)
    (hk : kept ≤ den)
    (hl : SharedReceiptStake.jointOK 20 1 1 jLawful)
    (hf : SharedReceiptStake.jointOK 20 8 8 jFragmented) :
    exampleAdvantage den kept 1 0 ≤ exampleAdvantage den kept jLawful jFragmented ∧
      exampleAdvantage den kept jLawful jFragmented ≤ exampleAdvantage den kept 0 8 := by
  unfold SharedReceiptStake.jointOK at hl hf
  have hk' : 0 ≤ den - kept := by omega
  have h1 := Int.mul_le_mul_of_nonneg_left
    (show 28 - 4 * (jFragmented - jLawful) ≤ 28 - 4 * ((0 : Int) - 1) by omega) hk'
  have h2 := Int.mul_le_mul_of_nonneg_left
    (show 28 - 4 * ((8 : Int) - 0) ≤ 28 - 4 * (jFragmented - jLawful) by omega) hk'
  rw [exampleAffine, exampleAffine, exampleAffine]
  omega

end RetainedOwnership
