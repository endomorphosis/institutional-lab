import ReproductiveEcology

/-! Exact conditional demographic and intervention models.
No theorem below establishes stationarity, human calibration or full-kernel ESS. -/
namespace ViableInvasion

def populationEnd (initial births deaths arrivals departures : Int) : Int :=
  initial + births - deaths + arrivals - departures

theorem populationReplacementIff (n b d i e : Int) :
    n ≤ populationEnd n b d i e ↔ d + e ≤ b + i := by
  unfold populationEnd; omega

theorem closedPopulationDeclines (n b d : Int) (h : b < d) :
    populationEnd n b d 0 0 < n := by unfold populationEnd; omega

theorem migrationCanMaskReplacementFailure :
    populationEnd 100 2 10 12 0 = 104 ∧ 2 < (10 : Int) := by decide

theorem positivePopulationDoesNotImplyReplacement :
    0 < populationEnd 100 0 1 0 0 ∧ populationEnd 100 0 1 0 0 < 100 := by decide

-- Two-stage projection, common positive denominator q:
-- J' = f A/q; A' = (s J + a A)/q.
-- f is recruitment to the juvenile stage, s juvenile survival to adulthood,
-- a adult retention. Sex ratio, density and resources are fixed abstractions.
def juvenileNumerator (f adults : Int) : Int := f * adults
def adultNumerator (s a juveniles adults : Int) : Int := s * juveniles + a * adults
def replacementGap (f s a q : Int) : Int := s*f + q*a - q*q
def weightedPopulation (s q juveniles adults : Int) : Int := s*juveniles + q*adults
def weightedNextNumerator (f s a q juveniles adults : Int) : Int :=
  s * juvenileNumerator f adults + q * adultNumerator s a juveniles adults

theorem twoStageWeightedDrift (f s a q juveniles adults : Int) :
    weightedNextNumerator f s a q juveniles adults -
      q * weightedPopulation s q juveniles adults =
      replacementGap f s a q * adults := by
  unfold weightedNextNumerator juvenileNumerator adultNumerator weightedPopulation replacementGap
  simp only [Int.mul_add, Int.mul_sub, Int.sub_mul, Int.add_mul, Int.mul_assoc]
  omega

theorem twoStageReplacementThreshold (f s a q : Int) :
    0 < replacementGap f s a q ↔ q*(q-a) < s*f := by
  unfold replacementGap
  simp only [Int.mul_sub]
  omega

theorem twoStagePositiveDrift (f s a q j adults : Int)
    (ha : 0 < adults) (hg : 0 < replacementGap f s a q) :
    q * weightedPopulation s q j adults < weightedNextNumerator f s a q j adults := by
  have hp := Int.mul_pos hg ha
  rw [← twoStageWeightedDrift f s a q j adults] at hp
  omega

theorem twoStageNegativeDrift (f s a q j adults : Int)
    (ha : 0 < adults) (hg : replacementGap f s a q < 0) :
    weightedNextNumerator f s a q j adults < q * weightedPopulation s q j adults := by
  have hp : replacementGap f s a q * adults < 0 := Int.mul_neg_of_neg_of_pos hg ha
  rw [← twoStageWeightedDrift f s a q j adults] at hp
  omega

theorem twoStageBoundaryDrift (f s a q j adults : Int)
    (hg : replacementGap f s a q = 0) :
    weightedNextNumerator f s a q j adults = q * weightedPopulation s q j adults := by
  have h := twoStageWeightedDrift f s a q j adults
  rw [hg, Int.zero_mul] at h
  omega

theorem positiveFixedPointRequiresBoundary (f s a q j adults : Int)
    (ha : 0 < adults)
    (hj : juvenileNumerator f adults = q*j)
    (had : adultNumerator s a j adults = q*adults) :
    replacementGap f s a q = 0 := by
  have h := twoStageWeightedDrift f s a q j adults
  unfold weightedNextNumerator weightedPopulation at h
  rw [hj, had] at h
  have hzero : replacementGap f s a q * adults = 0 := by
    simp only [Int.mul_add, Int.mul_assoc] at h
    have comm : s*(q*j) = q*(s*j) := by
      rw [← Int.mul_assoc, Int.mul_comm s q, Int.mul_assoc]
    rw [comm] at h
    omega
  have hz := Int.mul_eq_zero.mp hzero
  rcases hz with hg | hadult
  · exact hg
  · omega

theorem weightedPopulationPositive (s q j adults : Int)
    (hs : 0 ≤ s) (hq : 0 < q) (hj : 0 ≤ j) (ha : 0 < adults) :
    0 < weightedPopulation s q j adults := by
  have h1 := Int.mul_nonneg hs hj
  have h2 := Int.mul_pos hq ha
  unfold weightedPopulation; omega

theorem projectionIsMonotone (f s a j₁ j₂ a₁ a₂ : Int)
    (hf : 0 ≤ f) (hs : 0 ≤ s) (ha : 0 ≤ a)
    (hj : j₁ ≤ j₂) (had : a₁ ≤ a₂) :
    juvenileNumerator f a₁ ≤ juvenileNumerator f a₂ ∧
    adultNumerator s a j₁ a₁ ≤ adultNumerator s a j₂ a₂ := by
  have h1 := Int.mul_le_mul_of_nonneg_left had hf
  have h2 := Int.mul_le_mul_of_nonneg_left hj hs
  have h3 := Int.mul_le_mul_of_nonneg_left had ha
  unfold juvenileNumerator adultNumerator
  omega

-- Total food costs must share the same accounting units.
def foodNeed (maintenance bonds care reproduction defense administration : Int) : Int :=
  maintenance + bonds + care + reproduction + defense + administration

def foodEnd (initial harvest need : Int) : Int := initial + harvest - need

theorem allCostsFeasibleIff (initial harvest need : Int) :
    0 ≤ foodEnd initial harvest need ↔ need ≤ initial + harvest := by
  unfold foodEnd; omega

theorem bondCostsCanBreakFeasibility :
    0 ≤ foodEnd 0 10 (foodNeed 6 0 2 2 0 0) ∧
    foodEnd 0 10 (foodNeed 6 2 2 2 0 0) < 0 := by decide

theorem increasedFoodCostCannotImproveBudget (initial harvest need extra : Int)
    (h : 0 ≤ extra) : foodEnd initial harvest (need+extra) ≤ foodEnd initial harvest need := by
  unfold foodEnd; omega

theorem renewableBudgetFailure (initial totalGrowth totalHarvest : Int)
    (h : initial+totalGrowth < totalHarvest) : initial+totalGrowth-totalHarvest < 0 := by omega

-- Per-group physical stock balance plus full replacement ensures no
-- drawdown in that observed window, not future ecological stationarity.
theorem occupiedGroupBudgetNondepletion (initial final growth harvest : Int)
    (hb : final = initial+growth-harvest) (hg : harvest ≤ growth) :
    initial ≤ final := by omega

theorem populationRetentionScreenAllowsDecline :
    (3*16 : Int) ≤ 4*12 ∧ (12 : Int) < 16 := by decide

-- A true status-quo arm only adds a tracking label. It does not restore an
-- earlier constitution. The physical projection excludes tracking metadata.
structure AssayState where
  regime : Nat
  food : Int
  population : Int
  origin : Nat
  deriving DecidableEq, Repr

def physical (s : AssayState) := (s.regime, s.food, s.population)
def tagControl (s : AssayState) (label : Nat) : AssayState := {s with origin := label}
def install (s : AssayState) (candidate label : Nat) : AssayState :=
  {s with regime := candidate, origin := label}

theorem trueControlPreservesPhysicalState (s : AssayState) (label : Nat) :
    physical (tagControl s label) = physical s := by rfl

theorem sameActualRegimeMatchesControl (s : AssayState) (label : Nat) :
    install s s.regime label = tagControl s label := by cases s; rfl

theorem restorationDiffersWhenRegimeChanged (s : AssayState) (initial label : Nat)
    (h : initial ≠ s.regime) :
    physical (install s initial label) ≠ physical (tagControl s label) := by
  intro he
  have hr := congrArg Prod.fst he
  exact h hr

theorem interventionKeepsBudgetAndPopulation (s : AssayState) (candidate label : Nat) :
    (install s candidate label).food = s.food ∧
    (install s candidate label).population = s.population := by constructor <;> rfl

-- Pure-mutant tie checks are insufficient for arbitrary mixed mutants in a
-- complete game with more than two strategies. All figures use one scale.
inductive Strategy where
  | resident | mutantA | mutantB
  deriving DecidableEq, Repr

def counterexamplePayoff : Strategy → Strategy → Int
  | .resident, .resident => 0
  | .resident, _ => 1
  | .mutantA, .mutantB => 4
  | .mutantB, .mutantA => 4
  | _, _ => 0

def contestAgainst (mutant : Strategy) : ReproductiveEcology.Contest :=
  ⟨counterexamplePayoff .resident .resident,
   counterexamplePayoff mutant .resident,
   counterexamplePayoff .resident mutant,
   counterexamplePayoff mutant mutant⟩
def residentPureA := contestAgainst .mutantA
def residentPureB := contestAgainst .mutantB

def residentAgainstEqualMixtureNumerator : Int :=
  2 * (counterexamplePayoff .resident .mutantA + counterexamplePayoff .resident .mutantB)
def equalMixtureSelfNumerator : Int :=
  counterexamplePayoff .mutantA .mutantA + counterexamplePayoff .mutantA .mutantB +
  counterexamplePayoff .mutantB .mutantA + counterexamplePayoff .mutantB .mutantB

theorem equalMixtureTiesAgainstResident :
    counterexamplePayoff .mutantA .resident + counterexamplePayoff .mutantB .resident =
    2*counterexamplePayoff .resident .resident := by decide

theorem equalMixtureViolatesESSSecondCondition :
    residentAgainstEqualMixtureNumerator < equalMixtureSelfNumerator := by decide


theorem pureTieChecksCanMissMixedMutant :
    ReproductiveEcology.PairESS residentPureA ∧
    ReproductiveEcology.PairESS residentPureB ∧
    (2 * (1+1) : Int) < (0+4+4+0) := by decide

theorem strictPureAdvantagesProtectTwoWayMixture (gapA gapB weightA weightB : Int)
    (ha : 0 < gapA) (hb : 0 < gapB)
    (hwa : 0 ≤ weightA) (hwb : 0 ≤ weightB) (hw : 0 < weightA+weightB) :
    0 < weightA*gapA + weightB*gapB := by
  have hna := Int.mul_nonneg hwa (Int.le_of_lt ha)
  have hnb := Int.mul_nonneg hwb (Int.le_of_lt hb)
  have cases : 0 < weightA ∨ 0 < weightB := by omega
  rcases cases with h | h
  · have hp := Int.mul_pos h ha; omega
  · have hp := Int.mul_pos h hb; omega

end ViableInvasion
