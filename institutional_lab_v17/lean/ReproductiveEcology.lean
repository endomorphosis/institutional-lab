import SocialGenetics

/-!
Conditional analytical models of reproductive and ecological strategy stability.
Payoffs are exact scaled integers. Pairwise ESS below is the standard symmetric
single-population game condition against one specified alternative. Checking a
finite strategy set does not cover unrepresented mutants, mixtures, adaptive
policies, variable environments, age structure or the full simulation kernel.
-/
namespace ReproductiveEcology

structure Contest where
  rr : Int
  mr : Int
  rm : Int
  mm : Int
  deriving Repr

def firstGap (g : Contest) : Int := g.rr-g.mr
def secondGap (g : Contest) : Int := g.rm-g.mm

def PairESS (g : Contest) : Prop :=
  g.mr < g.rr ∨ (g.rr = g.mr ∧ g.mm < g.rm)

instance (g : Contest) : Decidable (PairESS g) := inferInstanceAs
  (Decidable (g.mr < g.rr ∨ (g.rr = g.mr ∧ g.mm < g.rm)))

-- Resident payoff minus mutant payoff in a population with mutant fraction m/s.
def mixtureGap (g : Contest) (s m : Int) : Int :=
  ((s-m)*g.rr+m*g.rm)-((s-m)*g.mr+m*g.mm)

theorem mixtureGapDecomposition (g : Contest) (s m : Int) :
    mixtureGap g s m = (s-m)*firstGap g+m*secondGap g := by
  unfold mixtureGap firstGap secondGap
  simp only [Int.mul_sub, Int.sub_mul]
  omega

theorem strictResidentAdvantageSuffices (g : Contest) (h : g.mr < g.rr) :
    PairESS g := Or.inl h

theorem tiedResidentRequiresSecondCondition (g : Contest) (h : g.rr = g.mr) :
    PairESS g ↔ g.mm < g.rm := by
  unfold PairESS
  omega

theorem invadingMutantExcludesPairESS (g : Contest) (h : g.rr < g.mr) :
    ¬ PairESS g := by
  unfold PairESS
  omega

theorem doubleTieIsNotStrictESS (g : Contest) (h1 : g.rr = g.mr)
    (h2 : g.rm = g.mm) : ¬ PairESS g := by
  unfold PairESS
  omega

theorem secondConditionGivesPositiveMixtureGap (g : Contest) (s m : Int)
    (h1 : g.rr = g.mr) (h2 : g.mm < g.rm) (hm : 0 < m) :
    0 < mixtureGap g s m := by
  rw [mixtureGapDecomposition]
  have hz : firstGap g = 0 := by unfold firstGap; omega
  rw [hz, Int.mul_zero, Int.zero_add]
  exact Int.mul_pos hm (by unfold secondGap; omega)

theorem strictGapSurvivesBoundedMutantMass (g : Contest) (s m : Int)
    (h : m*(firstGap g-secondGap g) < s*firstGap g) :
    0 < mixtureGap g s m := by
  rw [mixtureGapDecomposition]
  simp only [Int.sub_mul, Int.mul_sub] at h ⊢
  omega

theorem favorableBothGapsProtectEveryMixture (g : Contest) (s m : Int)
    (hfirst : 0 < firstGap g) (hsecond : 0 ≤ secondGap g)
    (hm : 0 ≤ m) (hms : m < s) : 0 < mixtureGap g s m := by
  rw [mixtureGapDecomposition]
  have hp := Int.mul_pos (show 0 < s-m by omega) hfirst
  have hn := Int.mul_nonneg hm hsecond
  omega

-- For mutual invasion, this is the interior zero-payoff-gap composition.
-- It is an equilibrium identity, not a claim about arbitrary ecological dynamics.
def interiorScale (g : Contest) : Int := secondGap g-firstGap g
def interiorMutants (g : Contest) : Int := -firstGap g

theorem mutualInvasionHasInteriorComposition (g : Contest)
    (ha : firstGap g < 0) (hb : 0 < secondGap g) :
    0 < interiorMutants g ∧ interiorMutants g < interiorScale g := by
  unfold interiorMutants interiorScale
  omega

theorem interiorCompositionEqualizesPayoffs (g : Contest) :
    mixtureGap g (interiorScale g) (interiorMutants g) = 0 := by
  rw [mixtureGapDecomposition]
  unfold interiorScale interiorMutants
  simp only [Int.sub_neg, Int.sub_add_cancel, Int.neg_mul]
  rw [Int.mul_comm (secondGap g) (firstGap g)]
  omega

-- Pure-strategy ESS relative to the declared finite action set only.
def RestrictedESS {α : Type} (payoff : α → α → Int) (resident : α) : Prop :=
  ∀ mutant, mutant ≠ resident → PairESS
    ⟨payoff resident resident, payoff mutant resident,
      payoff resident mutant, payoff mutant mutant⟩

theorem strictNashImpliesRestrictedESS {α : Type} (payoff : α → α → Int)
    (resident : α)
    (h : ∀ mutant, mutant ≠ resident → payoff mutant resident < payoff resident resident) :
    RestrictedESS payoff resident := by
  intro mutant hn
  exact Or.inl (h mutant hn)

-- Hypothetical resource-restraint game in common reproductive-value units.
-- Each restrained actor contributes ecological benefit b to both actors and
-- pays c. An overharvester gains g. When facing restraint, the overharvester
-- loses penalty p and the restrainer pays enforcement cost k.
def restraintContest (baseline benefit cost gain penalty enforcementCost : Int) : Contest :=
  ⟨baseline+2*benefit-cost, baseline+benefit+gain-penalty,
   baseline+benefit-cost-enforcementCost, baseline+gain⟩

theorem restraintFirstGap (u b c g p k : Int) :
    firstGap (restraintContest u b c g p k) = b-c-g+p := by
  simp only [firstGap, restraintContest]
  omega

theorem restraintSecondGap (u b c g p k : Int) :
    secondGap (restraintContest u b c g p k) = b-c-g-k := by
  simp only [secondGap, restraintContest]
  omega

theorem restraintESSPreciselyWhenBenefitPlusPenaltyExceedsCosts
    (u b c g p k : Int) (hp : 0 ≤ p) (hk : 0 ≤ k) :
    PairESS (restraintContest u b c g p k) ↔ c+g < b+p := by
  simp only [PairESS, restraintContest]
  omega

theorem insufficientEnforcementPermitsOverharvesterInvasion
    (u b c g p k : Int) (h : b+p < c+g) :
    (restraintContest u b c g p k).rr < (restraintContest u b c g p k).mr := by
  simp only [restraintContest]
  omega

theorem enforcementThresholdEqualityIsNotESS
    (u b c g p k : Int) (hp : 0 ≤ p) (hk : 0 ≤ k) (h : b+p = c+g) :
    ¬ PairESS (restraintContest u b c g p k) := by
  rw [restraintESSPreciselyWhenBenefitPlusPenaltyExceedsCosts _ _ _ _ _ _ hp hk]
  omega

def reverseContest (g : Contest) : Contest := ⟨g.mm,g.rm,g.mr,g.rr⟩

theorem enforcementCanCreateBistability :
    PairESS (restraintContest 0 3 2 2 2 1) ∧
    PairESS (reverseContest (restraintContest 0 3 2 2 2 1)) := by decide

theorem sameRestraintFailsWithoutEnforcement :
    ¬ PairESS (restraintContest 0 3 2 2 0 0) ∧
    PairESS (reverseContest (restraintContest 0 3 2 2 0 0)) := by decide

theorem strongEcologicalReturnCanSupportUnenforcedRestraint :
    PairESS (restraintContest 0 6 2 2 0 0) ∧
    ¬ PairESS (reverseContest (restraintContest 0 6 2 2 0 0)) := by decide

-- Assortment is a correlation parameter, not an ancestry label. Same scale.
def assortmentAdvantage (association benefit cost scale : Int) : Int :=
  association*benefit-scale*cost

theorem assortmentThreshold (association benefit cost scale : Int) :
    0 < assortmentAdvantage association benefit cost scale ↔
      scale*cost < association*benefit := by
  unfold assortmentAdvantage
  omega

theorem unrelatedCostlyHelpingDisfavored (benefit cost scale : Int)
    (hc : 0 < cost) (hs : 0 < scale) :
    assortmentAdvantage 0 benefit cost scale < 0 := by
  have h := Int.mul_pos hs hc
  unfold assortmentAdvantage
  simp only [Int.zero_mul]
  omega

-- Expected mature offspring numerator, with common survival-probability scale.
def matureNumerator (births survival : Int) : Int := births*survival

theorem moreBirthsNeedNotGiveMoreMatureOffspring :
    matureNumerator 8 2 < matureNumerator 3 8 := by decide

theorem fertilityInvestmentThreshold (fastBirths fastSurvival slowBirths slowSurvival : Int) :
    matureNumerator fastBirths fastSurvival < matureNumerator slowBirths slowSurvival ↔
      fastBirths*fastSurvival < slowBirths*slowSurvival := Iff.rfl

theorem improvedSurvivalCannotReduceExpectedMaturity (births low high : Int)
    (hb : 0 ≤ births) (h : low ≤ high) :
    matureNumerator births low ≤ matureNumerator births high := by
  exact Int.mul_le_mul_of_nonneg_left h hb

-- Cost is in the same reproductive-value units as benefit, not arbitrary money.
def extraBondGain (matureBenefit displacedCare searchCost maintenanceCost : Int) : Int :=
  matureBenefit-displacedCare-searchCost-maintenanceCost

theorem extraBondThreshold (benefit care search maintenance : Int) :
    0 < extraBondGain benefit care search maintenance ↔
      care+search+maintenance < benefit := by
  unfold extraBondGain
  omega

theorem extraBondFailsWhenCostsExceedBenefit (benefit care search maintenance : Int)
    (h : benefit < care+search+maintenance) :
    extraBondGain benefit care search maintenance < 0 := by
  unfold extraBondGain
  omega

-- Refusing a currently available mate trades acceptance probability for value.
def mateChoiceNumerator (acceptance offspringValue : Int) : Int := acceptance*offspringValue

theorem higherMateValueCanLoseThroughRejection :
    mateChoiceNumerator 2 10 < mateChoiceNumerator 8 4 := by decide

-- Exact integer core of the runtime stock-limited replenishment and harvest.
-- Python converts the configured fraction through Fraction(str(value)) before
-- flooring. The rational numerator/scale here represents that decimal value.
def boundedRegrowth (stock capacity rate numerator scale : Nat) : Nat :=
  min rate (min (capacity-stock) (stock*numerator/scale))

theorem regrowthAtZeroIsZero (capacity rate numerator scale : Nat) :
    boundedRegrowth 0 capacity rate numerator scale = 0 := by
  simp [boundedRegrowth]

theorem regrowthAtCapacityIsZero (capacity rate numerator scale : Nat) :
    boundedRegrowth capacity capacity rate numerator scale = 0 := by
  simp [boundedRegrowth]

theorem regrowthBoundedByRate (stock capacity rate numerator scale : Nat) :
    boundedRegrowth stock capacity rate numerator scale ≤ rate := by
  exact Nat.min_le_left _ _

theorem regrowthPreservesCapacity (stock capacity rate numerator scale : Nat)
    (h : stock ≤ capacity) :
    stock+boundedRegrowth stock capacity rate numerator scale ≤ capacity := by
  have h1 : boundedRegrowth stock capacity rate numerator scale ≤ capacity-stock :=
    Nat.le_trans (Nat.min_le_right _ _) (Nat.min_le_left _ _)
  omega

def protectedHarvest (stock reserve request : Nat) : Nat := min (stock-reserve) request

theorem protectedHarvestCannotOverdraw (stock reserve request : Nat) :
    protectedHarvest stock reserve request ≤ stock := by
  have h := Nat.min_le_left (stock-reserve) request
  unfold protectedHarvest
  omega

theorem protectedHarvestPreservesAvailableReserve (stock reserve request : Nat) :
    min stock reserve ≤ stock-protectedHarvest stock reserve request := by
  have h := Nat.min_le_left (stock-reserve) request
  unfold protectedHarvest
  omega

theorem protectedHarvestCannotMeetRequestAboveAvailable (stock reserve request : Nat)
    (h : stock-reserve < request) : protectedHarvest stock reserve request < request := by
  unfold protectedHarvest
  omega

-- Conservation equations apply to stated material units, not utility.
def renewableNext (stock regeneration harvest loss : Int) : Int :=
  stock+regeneration-harvest-loss

theorem renewableLedger (stock regeneration harvest loss : Int) :
    renewableNext stock regeneration harvest loss+harvest+loss = stock+regeneration := by
  unfold renewableNext
  omega

theorem renewableNondepletionIff (stock regeneration harvest loss : Int) :
    stock ≤ renewableNext stock regeneration harvest loss ↔ harvest+loss ≤ regeneration := by
  unfold renewableNext
  omega

theorem renewableFeasibleIff (stock regeneration harvest loss : Int) :
    0 ≤ renewableNext stock regeneration harvest loss ↔ harvest+loss ≤ stock+regeneration := by
  unfold renewableNext
  omega

theorem overharvestDepletesStock (stock regeneration harvest loss : Int)
    (h : regeneration < harvest+loss) : renewableNext stock regeneration harvest loss < stock := by
  unfold renewableNext
  omega

def finiteNext (stock extraction : Int) : Int := stock-extraction

theorem finiteStockLedger (stock extraction : Int) :
    finiteNext stock extraction+extraction = stock := by
  unfold finiteNext
  omega

theorem finiteStockCannotRegenerate (stock extraction : Int) (h : 0 ≤ extraction) :
    finiteNext stock extraction ≤ stock := by unfold finiteNext; omega

theorem cumulativeExtractionBound (initial remaining extracted : Int)
    (hledger : remaining+extracted = initial) (hremaining : 0 ≤ remaining) :
    extracted ≤ initial := by omega

theorem positiveExtractionCannotPersistPastBudget (initial rate ticks remaining : Int)
    (hledger : remaining+ticks*rate = initial) (hremaining : 0 ≤ remaining)
    (hexcess : initial < ticks*rate) : False := by omega

-- Ecological viability is distinct from an inability to detect an invading mutant.
def ViableResident (matureBirths adultDeaths : Int) : Prop := adultDeaths ≤ matureBirths
instance (b d : Int) : Decidable (ViableResident b d) := inferInstanceAs (Decidable (d ≤ b))

theorem belowReplacementIsNotViable (births deaths : Int) (h : births < deaths) :
    ¬ ViableResident births deaths := by unfold ViableResident; omega

theorem commonExtinctionDoesNotEstablishViability :
    (0 : Int) = 0 ∧ ¬ ViableResident 0 1 := by decide

-- Success at one level can oppose success at another, with no contradiction.
structure Outcome where
  lineage : Int
  kinPersistence : Int
  socialResource : Int
  deriving Repr

theorem multilevelObjectivesCanConflict :
    let extracting : Outcome := ⟨9,3,1⟩
    let conserving : Outcome := ⟨4,8,12⟩
    conserving.lineage < extracting.lineage ∧
    extracting.kinPersistence < conserving.kinPersistence ∧
    extracting.socialResource < conserving.socialResource := by decide

end ReproductiveEcology
