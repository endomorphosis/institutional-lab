import ResourceSelection

/-!
Finite-population gene/culture interpretation bounds. A "locus" is an abstract
binary inherited state, not a human gene, ethnicity, ideology or political type.
All identities use exact integer counts or scaled parent credits. Probabilities
are represented by numerators and explicitly positive common denominators.
These results are not executable refinement, fixation or unrestricted ESS proofs.
-/
namespace Coevolution

-- A realized, closed-population ledger for ONE binary locus. Each death is
-- classified by the actual allele at death, not by an ancestor's allele.
structure GeneEvents where
  inherited0 : Int
  inherited1 : Int
  mutation01 : Int
  mutation10 : Int
  deaths0 : Int
  deaths1 : Int
  intervention01 : Int
  intervention10 : Int
  deriving Repr

structure Census where
  zero : Int
  one : Int
  deriving DecidableEq, Repr

def total (c : Census) : Int := c.zero+c.one

def applyEvents (c : Census) (e : GeneEvents) : Census :=
  ⟨c.zero+e.inherited0-e.mutation01+e.mutation10-e.deaths0-
      e.intervention01+e.intervention10,
   c.one+e.inherited1+e.mutation01-e.mutation10-e.deaths1+
      e.intervention01-e.intervention10⟩

def addEvents (e f : GeneEvents) : GeneEvents :=
  ⟨e.inherited0+f.inherited0, e.inherited1+f.inherited1,
   e.mutation01+f.mutation01, e.mutation10+f.mutation10,
   e.deaths0+f.deaths0, e.deaths1+f.deaths1,
   e.intervention01+f.intervention01, e.intervention10+f.intervention10⟩

theorem exactAlleleBalance (c : Census) (e : GeneEvents) :
    (applyEvents c e).one-c.one = e.inherited1+e.mutation01-e.mutation10-
      e.deaths1+e.intervention01-e.intervention10 := by
  dsimp [applyEvents]
  omega

theorem exactPopulationBalance (c : Census) (e : GeneEvents) :
    total (applyEvents c e)-total c =
      e.inherited0+e.inherited1-e.deaths0-e.deaths1 := by
  dsimp [total, applyEvents]
  omega

theorem eventLedgerComposes (c : Census) (e f : GeneEvents) :
    applyEvents (applyEvents c e) f = applyEvents c (addEvents e f) := by
  cases c
  simp only [applyEvents, addEvents, Census.mk.injEq]
  constructor <;> omega

-- These bounds concern cumulative net availability; they do NOT certify an
-- arbitrary event order or a per-child Mendelian sampling implementation.
def AdmissibleEvents (c : Census) (e : GeneEvents) : Prop :=
  0 ≤ c.zero ∧ 0 ≤ c.one ∧
  0 ≤ e.inherited0 ∧ 0 ≤ e.inherited1 ∧
  0 ≤ e.mutation01 ∧ 0 ≤ e.mutation10 ∧
  0 ≤ e.deaths0 ∧ 0 ≤ e.deaths1 ∧
  0 ≤ e.intervention01 ∧ 0 ≤ e.intervention10 ∧
  e.mutation01 ≤ e.inherited0 ∧ e.mutation10 ≤ e.inherited1 ∧
  e.deaths0+e.intervention01 ≤
    c.zero+e.inherited0-e.mutation01+e.mutation10+e.intervention10 ∧
  e.deaths1+e.intervention10 ≤
    c.one+e.inherited1+e.mutation01-e.mutation10+e.intervention01

theorem admissibleEventsGiveNonnegativeCensus (c : Census) (e : GeneEvents)
    (h : AdmissibleEvents c e) :
    0 ≤ (applyEvents c e).zero ∧ 0 ≤ (applyEvents c e).one := by
  unfold AdmissibleEvents at h
  dsimp [applyEvents]
  omega

theorem interventionsMustAppearInAlleleBalance (c : Census) (e : GeneEvents)
    (h : e.intervention10 < e.intervention01) :
    c.one+e.inherited1+e.mutation01-e.mutation10-e.deaths1 <
      (applyEvents c e).one := by
  dsimp [applyEvents]
  omega

-- Birth-death comparison (Moran-style, not a fixation theorem). Population N;
-- k focal individuals; positive fitness-weighted parent choice; uniform death.
-- P(up)=upMass/transitionDenom; P(down)=downMass/transitionDenom.
def upMass (N k focalFitness : Int) : Int := k*(N-k)*focalFitness
def downMass (N k residentFitness : Int) : Int := k*(N-k)*residentFitness
def transitionDenom (N k focalFitness residentFitness : Int) : Int :=
  N*(k*focalFitness+(N-k)*residentFitness)

theorem finitePopulationDriftIdentity (N k focalFitness residentFitness : Int) :
    upMass N k focalFitness-downMass N k residentFitness =
      k*(N-k)*(focalFitness-residentFitness) := by
  simp only [upMass, downMass, Int.mul_sub]

theorem validTransitionMasses (N k focalFitness residentFitness : Int)
    (hk : 0 < k) (hN : k < N)
    (hf : 0 < focalFitness) (hr : 0 < residentFitness) :
    0 ≤ upMass N k focalFitness ∧ 0 ≤ downMass N k residentFitness ∧
      0 < transitionDenom N k focalFitness residentFitness := by
  have hn : 0 < N-k := by omega
  have hp : 0 < N := by omega
  have hu := Int.mul_pos (Int.mul_pos hk hn) hf
  have hd := Int.mul_pos (Int.mul_pos hk hn) hr
  have hf' := Int.mul_pos hk hf
  have hr' := Int.mul_pos hn hr
  have ht := Int.mul_pos hp (show 0 < k*focalFitness+(N-k)*residentFitness by omega)
  unfold upMass downMass transitionDenom
  omega

-- Staying at the same count accounts for the remaining probability mass.
theorem unchangedMassCompletesBirthDeathKernel
    (N k focalFitness residentFitness : Int) :
    transitionDenom N k focalFitness residentFitness-
      upMass N k focalFitness-downMass N k residentFitness =
      k*k*focalFitness+(N-k)*(N-k)*residentFitness := by
  unfold transitionDenom upMass downMass
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem transitionMassesDoNotExceedDenominator
    (N k focalFitness residentFitness : Int)
    (hk : 0 ≤ k) (hN : k ≤ N)
    (hf : 0 ≤ focalFitness) (hr : 0 ≤ residentFitness) :
    upMass N k focalFitness+downMass N k residentFitness ≤
      transitionDenom N k focalFitness residentFitness := by
  have hi := unchangedMassCompletesBirthDeathKernel N k focalFitness residentFitness
  have hnk : 0 ≤ N-k := by omega
  have hp := Int.mul_nonneg (Int.mul_nonneg hk hk) hf
  have hq := Int.mul_nonneg (Int.mul_nonneg hnk hnk) hr
  omega

def expectedFocalCountNumerator (N k focalFitness residentFitness : Int) : Int :=
  k*transitionDenom N k focalFitness residentFitness+
    upMass N k focalFitness-downMass N k residentFitness

theorem positiveDriftIffFocalFitnessExceedsResident
    (N k focalFitness residentFitness : Int) (hk : 0 < k) (hN : k < N) :
    downMass N k residentFitness < upMass N k focalFitness ↔
      residentFitness < focalFitness := by
  exact ResourceSelection.commonPositiveScalingPreservesInvasion
    residentFitness focalFitness (k*(N-k))
    (Int.mul_pos hk (show 0 < N-k by omega))

theorem neutralFitnessHasZeroDrift (N k fitness : Int) :
    upMass N k fitness = downMass N k fitness := rfl

-- At one mutant, interactions exclude self. Fitness is a common baseline plus
-- summed pair payoffs. The resident meets one mutant and N-2 other residents.
def rareFocalFitness (N baseline mutantAgainstResident : Int) : Int :=
  baseline+(N-1)*mutantAgainstResident

def rareResidentFitness (N baseline residentAgainstMutant residentAgainstResident : Int) : Int :=
  baseline+residentAgainstMutant+(N-2)*residentAgainstResident

theorem singleMutantPositiveDriftIffFinitePopulationThreshold
    (N baseline uMR uRM uRR : Int) (hN : 1 < N) :
    downMass N 1 (rareResidentFitness N baseline uRM uRR) <
      upMass N 1 (rareFocalFitness N baseline uMR) ↔
      uRM+(N-2)*uRR < (N-1)*uMR := by
  rw [positiveDriftIffFocalFitnessExceedsResident N 1 _ _ (by decide) hN]
  unfold rareFocalFitness rareResidentFitness
  omega

-- "Invasion" here is strictly the one-step expected-growth diagnostic, not
-- fixation probability above 1/N or persistence under frequency dependence.
theorem singleMutantExpectedCountAboveNeutralIffFiniteThreshold
    (N baseline uMR uRM uRR : Int) (hN : 1 < N)
    (hf : 0 < rareFocalFitness N baseline uMR)
    (hr : 0 < rareResidentFitness N baseline uRM uRR) :
    0 < transitionDenom N 1 (rareFocalFitness N baseline uMR)
      (rareResidentFitness N baseline uRM uRR) ∧
    (transitionDenom N 1 (rareFocalFitness N baseline uMR)
        (rareResidentFitness N baseline uRM uRR) <
      expectedFocalCountNumerator N 1 (rareFocalFitness N baseline uMR)
        (rareResidentFitness N baseline uRM uRR) ↔
      uRM+(N-2)*uRR < (N-1)*uMR) := by
  constructor
  · exact (validTransitionMasses N 1 _ _ (by decide) hN hf hr).2.2
  · have h := singleMutantPositiveDriftIffFinitePopulationThreshold N baseline uMR uRM uRR hN
    unfold expectedFocalCountNumerator
    simp only [Int.one_mul]
    omega

theorem rarePayoffAdvantageAgainstPureResidentsNeedNotGiveFinitePositiveDrift :
    (2 : Int) < 3 ∧
    0 < rareFocalFitness 4 10 3 ∧ 0 < rareResidentFitness 4 10 8 2 ∧
    upMass 4 1 (rareFocalFitness 4 10 3) <
      downMass 4 1 (rareResidentFitness 4 10 8 2) := by decide

-- Scaling all positive FITNESS weights leaves the transition probabilities
-- identical, not merely the sign. Scaling raw payoffs before an additive
-- baseline is different and is deliberately not asserted to be invariant.
theorem uniformFitnessScalingPreservesTransitionRatios
    (N k focalFitness residentFitness factor : Int) :
    upMass N k (factor*focalFitness)*transitionDenom N k focalFitness residentFitness =
      upMass N k focalFitness*transitionDenom N k (factor*focalFitness) (factor*residentFitness) ∧
    downMass N k (factor*residentFitness)*transitionDenom N k focalFitness residentFitness =
      downMass N k residentFitness*transitionDenom N k (factor*focalFitness) (factor*residentFitness) := by
  unfold upMass downMass transitionDenom
  simp only [Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  constructor <;> trivial

theorem positiveScalingKeepsTransitionDenominatorPositive
    (N k focalFitness residentFitness factor : Int)
    (hk : 0 < k) (hN : k < N) (hf : 0 < focalFitness)
    (hr : 0 < residentFitness) (hs : 0 < factor) :
    0 < transitionDenom N k (factor*focalFitness) (factor*residentFitness) := by
  exact (validTransitionMasses N k _ _ hk hN
    (Int.mul_pos hs hf) (Int.mul_pos hs hr)).2.2

-- Exact two-group Price decomposition WITH transmission. n_i and a_i are
-- start-population size and focal count. W_i=sum_i scaled parental credits;
-- S_i=sum_i scaled credit*parent allele. For biparental inheritance q=2 allows
-- integer credits 2*survival + newborn-parent-count. W1+W2=q*N' is REQUIRED
-- for a frequency interpretation; the algebraic identity does not assume it.
def priceGap (a1 a2 n1 n2 actualFocal scale W1 W2 : Int) : Int :=
  scale*actualFocal*(n1+n2)-(a1+a2)*(W1+W2)

def withinNumerator (a1 a2 n1 n2 S1 S2 W1 W2 : Int) : Int :=
  (n1+n2)*(n2*(n1*S1-a1*W1)+n1*(n2*S2-a2*W2))

def betweenNumerator (a1 a2 n1 n2 W1 W2 : Int) : Int :=
  (a1*n2-a2*n1)*(W1*n2-W2*n1)

def transmissionNumerator (n1 n2 actualFocal scale S1 S2 : Int) : Int :=
  n1*n2*(n1+n2)*(scale*actualFocal-S1-S2)

theorem exactTwoGroupPriceDecomposition
    (a1 a2 n1 n2 actualFocal scale S1 S2 W1 W2 : Int) :
    n1*n2*priceGap a1 a2 n1 n2 actualFocal scale W1 W2 =
      withinNumerator a1 a2 n1 n2 S1 S2 W1 W2+
      betweenNumerator a1 a2 n1 n2 W1 W2+
      transmissionNumerator n1 n2 actualFocal scale S1 S2 := by
  unfold priceGap withinNumerator betweenNumerator transmissionNumerator
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem parentCreditBalanceConnectsPriceGapToObservedFrequency
    (a1 a2 n1 n2 actualFocal scale W1 W2 descendants : Int)
    (h : W1+W2 = scale*descendants) :
    priceGap a1 a2 n1 n2 actualFocal scale W1 W2 =
      scale*(actualFocal*(n1+n2)-(a1+a2)*descendants) := by
  unfold priceGap
  rw [h]
  simp only [Int.mul_sub, Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]

theorem positivePriceComparisonDenominator
    (n1 n2 W1 W2 : Int) (h1 : 0 < n1) (h2 : 0 < n2)
    (hw : 0 < W1+W2) : 0 < n1*n2*(n1+n2)*(W1+W2) := by
  exact Int.mul_pos (Int.mul_pos (Int.mul_pos h1 h2) (by omega)) hw

theorem extinctionDoesNotHavePositivePriceDenominator
    (n1 n2 W1 W2 : Int) (hw : W1+W2 = 0) :
    n1*n2*(n1+n2)*(W1+W2) = 0 := by rw [hw]; simp

theorem exactTransmissionEliminatesResidual
    (n1 n2 actualFocal scale S1 S2 : Int)
    (h : scale*actualFocal = S1+S2) :
    transmissionNumerator n1 n2 actualFocal scale S1 S2 = 0 := by
  unfold transmissionNumerator
  have hz : scale*actualFocal-S1-S2 = 0 := by omega
  rw [hz]
  simp

theorem betweenGroupAdvantageIffExpansionMatchesFocalComposition
    (a1 a2 n1 n2 W1 W2 : Int) (ha : a2*n1 < a1*n2) :
    0 < betweenNumerator a1 a2 n1 n2 W1 W2 ↔ W2*n1 < W1*n2 := by
  unfold betweenNumerator
  have hc := ResourceSelection.commonPositiveScalingPreservesInvasion
    0 (W1*n2-W2*n1) (a1*n2-a2*n1) (by omega)
  simp only [Int.mul_zero] at hc
  omega

theorem positiveBetweenGroupSelectionNeedNotOvercomeWithinGroupLoss :
    0 < betweenNumerator 8 2 10 10 30 10 ∧
    withinNumerator 8 2 10 10 17 0 30 10 < 0 ∧
    priceGap 8 2 10 10 17 1 30 10 < 0 := by decide

theorem betweenGroupSelectionCanOvercomeWithinGroupLoss :
    0 < betweenNumerator 8 2 10 10 30 10 ∧
    withinNumerator 8 2 10 10 20 1 30 10 < 0 ∧
    0 < priceGap 8 2 10 10 21 1 30 10 := by decide

theorem transmissionCanReversePositiveSelectionComponent :
    0 < withinNumerator 8 2 10 10 20 1 30 10+
      betweenNumerator 8 2 10 10 30 10 ∧
    transmissionNumerator 10 10 19 1 20 1 < 0 ∧
    priceGap 8 2 10 10 19 1 30 10 < 0 := by decide

-- Marker/cooperation linkage is conditional. Pair counts are (11,10,01,00).
-- Reciprocal exchange removes t from each coupled class and adds t to each
-- discordant class. This is an exact table operation, not a claim that a
-- finite stochastic birth sample equals a deterministic expectation.
structure HaplotypeCounts where
  both : Int
  markerOnly : Int
  helpOnly : Int
  neither : Int
  deriving Repr

def haplotypeTotal (h : HaplotypeCounts) : Int :=
  h.both+h.markerOnly+h.helpOnly+h.neither

def markerCount (h : HaplotypeCounts) : Int := h.both+h.markerOnly
def helpCount (h : HaplotypeCounts) : Int := h.both+h.helpOnly
def linkageNumerator (h : HaplotypeCounts) : Int :=
  h.both*h.neither-h.markerOnly*h.helpOnly

def reciprocalExchange (h : HaplotypeCounts) (t : Int) : HaplotypeCounts :=
  ⟨h.both-t, h.markerOnly+t, h.helpOnly+t, h.neither-t⟩

theorem reciprocalExchangePreservesPopulationAndAlleleMargins
    (h : HaplotypeCounts) (t : Int) :
    haplotypeTotal (reciprocalExchange h t) = haplotypeTotal h ∧
    markerCount (reciprocalExchange h t) = markerCount h ∧
    helpCount (reciprocalExchange h t) = helpCount h := by
  dsimp [haplotypeTotal, markerCount, helpCount, reciprocalExchange]
  omega

theorem boundedExchangePreservesNonnegativeCounts
    (h : HaplotypeCounts) (t : Int)
    (_hb : 0 ≤ h.both) (hm : 0 ≤ h.markerOnly)
    (hh : 0 ≤ h.helpOnly) (_hn : 0 ≤ h.neither)
    (ht : 0 ≤ t) (htb : t ≤ h.both) (htn : t ≤ h.neither) :
    0 ≤ (reciprocalExchange h t).both ∧
    0 ≤ (reciprocalExchange h t).markerOnly ∧
    0 ≤ (reciprocalExchange h t).helpOnly ∧
    0 ≤ (reciprocalExchange h t).neither := by
  dsimp [reciprocalExchange]
  omega

theorem reciprocalExchangeLinkageIdentity (h : HaplotypeCounts) (t : Int) :
    linkageNumerator (reciprocalExchange h t) =
      linkageNumerator h-t*haplotypeTotal h := by
  dsimp [linkageNumerator, reciprocalExchange, haplotypeTotal]
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem positiveExchangeStrictlyReducesLinkageNumerator
    (h : HaplotypeCounts) (t : Int)
    (hN : 0 < haplotypeTotal h) (ht : 0 < t) :
    linkageNumerator (reciprocalExchange h t) < linkageNumerator h := by
  rw [reciprocalExchangeLinkageIdentity]
  have hp := Int.mul_pos ht hN
  omega

theorem linkageNumeratorIsAssociationCrossProduct (h : HaplotypeCounts) :
    linkageNumerator h =
      h.both*haplotypeTotal h-markerCount h*helpCount h := by
  dsimp [linkageNumerator, haplotypeTotal, markerCount, helpCount]
  simp only [Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem reciprocalExchangeCanErasePerfectInitialAssociation :
    let h : HaplotypeCounts := ⟨2,0,0,2⟩
    0 < linkageNumerator h ∧
    linkageNumerator (reciprocalExchange h 1) = 0 ∧
    markerCount (reciprocalExchange h 1) = markerCount h ∧
    helpCount (reciprocalExchange h 1) = helpCount h := by decide

structure Haplotype where
  marker : Bool
  help : Bool
  deriving DecidableEq, Repr

def inheritSplit (p q : Haplotype) (markerFromFirst helpFromFirst : Bool) : Haplotype :=
  ⟨if markerFromFirst then p.marker else q.marker,
   if helpFromFirst then p.help else q.help⟩

def mutatePair (h : Haplotype) (flipMarker flipHelp : Bool) : Haplotype :=
  ⟨Bool.xor h.marker flipMarker, Bool.xor h.help flipHelp⟩

theorem sameSourceAndMatchedMutationPreserveLinkage
    (p q : Haplotype) (source flip : Bool)
    (hp : p.marker = p.help) (hq : q.marker = q.help) :
    (mutatePair (inheritSplit p q source source) flip flip).marker =
      (mutatePair (inheritSplit p q source source) flip flip).help := by
  cases source <;> simp [mutatePair, inheritSplit, hp, hq]

theorem recombinationCanBreakLinkedParents :
    let p : Haplotype := ⟨true,true⟩
    let q : Haplotype := ⟨false,false⟩
    p.marker = p.help ∧ q.marker = q.help ∧
    (inheritSplit p q true false).marker ≠ (inheritSplit p q true false).help := by decide

theorem independentMutationCanBreakLinkageWithoutRecombination :
    let p : Haplotype := ⟨true,true⟩
    (mutatePair p false true).marker ≠ (mutatePair p false true).help := by decide

end Coevolution
