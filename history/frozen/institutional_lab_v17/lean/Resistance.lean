import Std

/-!
Conditional internal-resistance incentives, not a political prediction.
Probability numerators have one positive denominator; payoffs are utility,
not food, descendants or reproductive fitness. Nash concerns unilateral moves
in the specified one-shot game, not coalitional stability, regime survival or
an unrestricted evolutionary-stability condition. No simulator refinement.
-/
namespace Resistance

-- pJoin/scale and pAbstain/scale condition on the SAME actions of everyone else.
-- Sanctions are action-conditional expected utility losses, not raw fines.
-- Public-success value and selective/expressive increments may be signed.
structure Participation where
  scale : Int
  pJoin : Int
  pAbstain : Int
  publicBenefit : Int
  selectiveBenefit : Int
  expressiveBenefit : Int
  opportunityCost : Int
  sanctionJoin : Int
  sanctionAbstain : Int
  deriving Repr

def ValidParticipation (p : Participation) : Prop :=
  0 < p.scale ∧ 0 ≤ p.pJoin ∧ p.pJoin ≤ p.scale ∧
  0 ≤ p.pAbstain ∧ p.pAbstain ≤ p.scale ∧
  0 ≤ p.opportunityCost ∧
  0 ≤ p.sanctionJoin ∧ 0 ≤ p.sanctionAbstain

-- Both payoffs are numerators over scale. No integer division or rounding.
def joinUtility (p : Participation) : Int :=
  p.pJoin*p.publicBenefit+
    p.scale*(p.selectiveBenefit+p.expressiveBenefit-p.opportunityCost-p.sanctionJoin)

def abstainUtility (p : Participation) : Int :=
  p.pAbstain*p.publicBenefit-p.scale*p.sanctionAbstain

def marginalUtility (p : Participation) : Int :=
  (p.pJoin-p.pAbstain)*p.publicBenefit+
    p.scale*(p.selectiveBenefit+p.expressiveBenefit-p.opportunityCost-
      (p.sanctionJoin-p.sanctionAbstain))

theorem exactMarginalParticipationPayoff (p : Participation) :
    joinUtility p-abstainUtility p = marginalUtility p := by
  unfold joinUtility abstainUtility marginalUtility
  simp only [Int.mul_add, Int.mul_sub, Int.sub_mul]
  omega

theorem profitableParticipationIffBenefitsExceedIncrementalCosts (p : Participation) :
    0 < marginalUtility p ↔
      p.scale*(p.opportunityCost+p.sanctionJoin-p.sanctionAbstain) <
        (p.pJoin-p.pAbstain)*p.publicBenefit+
          p.scale*(p.selectiveBenefit+p.expressiveBenefit) := by
  unfold marginalUtility
  simp only [Int.mul_add, Int.mul_sub]
  omega

theorem noProfitableParticipationIffIncrementalCostsCoverBenefits (p : Participation) :
    marginalUtility p ≤ 0 ↔
      (p.pJoin-p.pAbstain)*p.publicBenefit+
          p.scale*(p.selectiveBenefit+p.expressiveBenefit) ≤
        p.scale*(p.opportunityCost+p.sanctionJoin-p.sanctionAbstain) := by
  unfold marginalUtility
  simp only [Int.mul_add, Int.mul_sub]
  omega

theorem abstentionWeaklyOptimalIffMarginalNonpositive (p : Participation) :
    joinUtility p ≤ abstainUtility p ↔ marginalUtility p ≤ 0 := by
  have h := exactMarginalParticipationPayoff p
  omega

theorem commonSanctionsCancelFromParticipationIncentive (p : Participation)
    (h : p.sanctionJoin = p.sanctionAbstain) :
    marginalUtility p = (p.pJoin-p.pAbstain)*p.publicBenefit+
      p.scale*(p.selectiveBenefit+p.expressiveBenefit-p.opportunityCost) := by
  unfold marginalUtility
  rw [h]
  simp

theorem increasedJoinSanctionChangesMarginalPayoff (p : Participation) (newSanction : Int) :
    marginalUtility p-marginalUtility {p with sanctionJoin := newSanction} =
      p.scale*(newSanction-p.sanctionJoin) := by
  unfold marginalUtility
  simp only [Int.mul_add, Int.mul_sub]
  omega

theorem increasedJoinSanctionWeaklyDeters (p : Participation) (newSanction : Int)
    (hq : 0 < p.scale) (hs : p.sanctionJoin ≤ newSanction) :
    marginalUtility {p with sanctionJoin := newSanction} ≤ marginalUtility p := by
  have hd := increasedJoinSanctionChangesMarginalPayoff p newSanction
  have hn := Int.mul_nonneg (Int.le_of_lt hq)
    (show 0 ≤ newSanction-p.sanctionJoin by omega)
  omega

theorem increasedSelectiveBenefitChangesMarginalPayoff (p : Participation) (newBenefit : Int) :
    marginalUtility {p with selectiveBenefit := newBenefit}-marginalUtility p =
      p.scale*(newBenefit-p.selectiveBenefit) := by
  unfold marginalUtility
  simp only [Int.mul_add, Int.mul_sub]
  omega

theorem increasedSelectiveBenefitWeaklyEncourages (p : Participation) (newBenefit : Int)
    (hq : 0 < p.scale) (hs : p.selectiveBenefit ≤ newBenefit) :
    marginalUtility p ≤ marginalUtility {p with selectiveBenefit := newBenefit} := by
  have hd := increasedSelectiveBenefitChangesMarginalPayoff p newBenefit
  have hn := Int.mul_nonneg (Int.le_of_lt hq)
    (show 0 ≤ newBenefit-p.selectiveBenefit by omega)
  omega

theorem noPivotalityAndCoveredPrivateBenefitsDeterParticipation (p : Participation)
    (hq : 0 < p.scale) (hp : p.pJoin = p.pAbstain)
    (hc : p.selectiveBenefit+p.expressiveBenefit ≤
      p.opportunityCost+p.sanctionJoin-p.sanctionAbstain) :
    marginalUtility p ≤ 0 := by
  have hn := Int.mul_nonneg (Int.le_of_lt hq)
    (show 0 ≤ p.opportunityCost+p.sanctionJoin-p.sanctionAbstain-
      (p.selectiveBenefit+p.expressiveBenefit) by omega)
  unfold marginalUtility
  rw [hp]
  simp only [Int.sub_self, Int.zero_mul, Int.zero_add]
  simp only [Int.mul_add, Int.mul_sub] at *
  omega

-- High success probability is not the marginal change in success probability.
theorem certainSharedSuccessNeedNotMotivateParticipation :
    let p : Participation := ⟨10,10,10,100,0,0,1,0,0⟩
    ValidParticipation p ∧ p.pJoin*p.publicBenefit > 0 ∧ marginalUtility p = -10 := by
  unfold ValidParticipation
  decide

theorem selectiveBenefitCanSupportNonpivotalParticipation :
    let p : Participation := ⟨10,10,10,100,3,0,1,1,0⟩
    ValidParticipation p ∧ p.pJoin = p.pAbstain ∧ marginalUtility p = 10 := by
  unfold ValidParticipation
  decide

theorem expressiveBenefitCanSupportNonpivotalParticipation :
    let p : Participation := ⟨10,0,0,100,0,3,1,1,0⟩
    ValidParticipation p ∧ p.pJoin = p.pAbstain ∧ marginalUtility p = 10 := by
  unfold ValidParticipation
  decide

theorem avoidingAbstentionSanctionCanMotivateParticipation :
    let p : Participation := ⟨10,0,0,100,0,0,1,1,3⟩
    ValidParticipation p ∧ p.pJoin = p.pAbstain ∧ marginalUtility p = 10 := by
  unfold ValidParticipation
  decide

theorem positivePivotalityAloneNeedNotCoverCosts :
    let p : Participation := ⟨10,2,1,10,0,0,2,0,0⟩
    ValidParticipation p ∧ p.pAbstain < p.pJoin ∧ marginalUtility p = -10 := by
  unfold ValidParticipation
  decide

-- A normal-form binary-action game; no assumed relation to an inherited trait.
variable {Person : Type} [DecidableEq Person]

def noParticipation : Person → Bool := fun _ => false

def changeAction (s : Person → Bool) (i : Person) (a : Bool) : Person → Bool :=
  fun j => if j = i then a else s j

def unilateralJoin (i : Person) : Person → Bool := changeAction noParticipation i true

def Nash (u : Person → (Person → Bool) → Int) (s : Person → Bool) : Prop :=
  ∀ i a, u i (changeAction s i a) ≤ u i s

theorem abstainingAtNoParticipationDoesNotChangeProfile (i : Person) :
    changeAction noParticipation i false = noParticipation := by
  funext j
  simp [changeAction, noParticipation]

theorem noParticipationNashIffNoProfitableUnilateralJoin
    (u : Person → (Person → Bool) → Int) :
    Nash u noParticipation ↔ ∀ i, u i (unilateralJoin i) ≤ u i noParticipation := by
  constructor
  · intro h i
    exact h i true
  · intro h i a
    cases a
    · rw [abstainingAtNoParticipationDoesNotChangeProfile]
      exact Int.le_refl _
    · exact h i

-- This bridge requires payoffs for BOTH actions at the same all-abstain context.
-- Each person's positive denominator may differ: only own payoffs are compared.
theorem conditionalNoParticipationNashIffEveryMarginalNonpositive
    (u : Person → (Person → Bool) → Int) (p : Person → Participation)
    (habstain : ∀ i, u i noParticipation = abstainUtility (p i))
    (hjoin : ∀ i, u i (unilateralJoin i) = joinUtility (p i)) :
    Nash u noParticipation ↔ ∀ i, marginalUtility (p i) ≤ 0 := by
  rw [noParticipationNashIffNoProfitableUnilateralJoin]
  constructor
  · intro h i
    have hi := h i
    rw [hjoin i, habstain i] at hi
    exact (abstentionWeaklyOptimalIffMarginalNonpositive (p i)).mp hi
  · intro h i
    rw [hjoin i, habstain i]
    exact (abstentionWeaklyOptimalIffMarginalNonpositive (p i)).mpr (h i)

theorem profitableUnilateralDeviationRefutesNash
    (u : Person → (Person → Bool) → Int) (s : Person → Bool)
    (i : Person) (a : Bool) (h : u i s < u i (changeAction s i a)) :
    ¬ Nash u s := by
  intro hn
  have hi := hn i a
  omega

theorem positiveMarginalParticipationRefutesNoParticipationNash
    (u : Person → (Person → Bool) → Int) (p : Person → Participation)
    (habstain : ∀ i, u i noParticipation = abstainUtility (p i))
    (hjoin : ∀ i, u i (unilateralJoin i) = joinUtility (p i))
    (i : Person) (h : 0 < marginalUtility (p i)) :
    ¬ Nash u noParticipation := by
  intro hn
  have hi := (conditionalNoParticipationNashIffEveryMarginalNonpositive
    u p habstain hjoin).mp hn i
  omega

-- Strict improvement by every member whose action changes. Nonmembers' welfare
-- is not constrained; this is not a consent or aggregate-welfare criterion.
def StrictCoalitionImprovement (u : Person → (Person → Bool) → Int)
    (before after : Person → Bool) : Prop :=
  (∃ i, before i ≠ after i) ∧
    ∀ i, before i ≠ after i → u i before < u i after

def joinCount (s : Fin 3 → Bool) : Nat :=
  (if s 0 then 1 else 0)+(if s 1 then 1 else 0)+(if s 2 then 1 else 0)

def thresholdUtility (threshold : Nat) (benefit cost : Fin 3 → Int)
    (i : Fin 3) (s : Fin 3 → Bool) : Int :=
  (if threshold ≤ joinCount s then benefit i else 0)-(if s i then cost i else 0)

def homogeneousThreshold (threshold : Nat) (benefit cost : Int) :=
  thresholdUtility threshold (fun _ => benefit) (fun _ => cost)

def firstPair : Fin 3 → Bool := fun i => decide (i.val < 2)
def allParticipate : Fin 3 → Bool := fun _ => true

theorem noParticipationNashCanHaveProfitableCoordinatedThreshold :
    Nash (homogeneousThreshold 2 6 2) noParticipation ∧
    StrictCoalitionImprovement (homogeneousThreshold 2 6 2) noParticipation firstPair := by
  constructor
  · unfold Nash
    decide
  · constructor
    · exact ⟨0, by decide⟩
    · decide

theorem minimumWinningCoalitionCanBeNash :
    Nash (homogeneousThreshold 2 6 2) firstPair := by
  unfold Nash
  decide

theorem redundantParticipationCanInviteFreeRiding :
    ¬ Nash (homogeneousThreshold 2 6 2) allParticipate := by
  unfold Nash
  decide

theorem nonpivotalParticipantWithPositiveCostPrefersWithdrawal
    (threshold : Nat) (benefit cost : Fin 3 → Int)
    (s : Fin 3 → Bool) (i : Fin 3)
    (hparticipates : s i = true) (hcost : 0 < cost i)
    (hbefore : threshold ≤ joinCount s)
    (hafter : threshold ≤ joinCount (changeAction s i false)) :
    thresholdUtility threshold benefit cost i s <
      thresholdUtility threshold benefit cost i (changeAction s i false) := by
  simp [thresholdUtility, hbefore, hafter, hparticipates, changeAction]
  omega

def aggregateUtility (u : Fin 3 → (Fin 3 → Bool) → Int) (s : Fin 3 → Bool) : Int :=
  u 0 s+u 1 s+u 2 s

theorem positiveAggregateSurplusNeedNotMakeCoalitionIndividuallyProfitable :
    let u := thresholdUtility 2 (fun i => if i = 0 then 8 else 1)
      (fun i => if i = 0 then 1 else 3)
    aggregateUtility u noParticipation < aggregateUtility u firstPair ∧
      ¬ StrictCoalitionImprovement u noParticipation firstPair := by
  dsimp
  constructor
  · decide
  · intro h
    have hi := h.2 (1 : Fin 3) (by decide)
    have hn : ¬ ((0 : Int) < -2) := by decide
    exact hn hi

-- These quantities are deliberately separate. Relating them requires a model
-- of resource use, survival and reproduction, not an equivocation over payoff.
structure Outcome where
  utility : Int
  expectedOffspring : Int
  deriving Repr

theorem utilityPreferenceNeedNotRankExpectedOffspring :
    let joining : Outcome := ⟨3,1⟩
    let abstaining : Outcome := ⟨1,2⟩
    abstaining.utility < joining.utility ∧
      0 < joining.expectedOffspring ∧ joining.expectedOffspring < abstaining.expectedOffspring := by
  decide

theorem strictlyIncreasingUtilityFitnessMapPreservesPreference
    (fitness : Int → Int) (join abstain : Int)
    (hmap : ∀ x y, x < y → fitness x < fitness y) (h : abstain < join) :
    fitness abstain < fitness join := hmap abstain join h

-- Food/resource accounting, separate from the utility model. Wages are a
-- transfer to enforcers, NOT a consumption loss. Operations and participation
-- consume resources; utility sanctions need not equal the material fine.
structure Stocks where
  residents : Int
  ruler : Int
  enforcers : Int
  deriving Repr

def stockTotal (s : Stocks) : Int := s.residents+s.ruler+s.enforcers

def settle (s : Stocks) (extraction fine wages operationCost participationCost : Int) : Stocks :=
  ⟨s.residents-extraction-fine-participationCost,
   s.ruler+extraction+fine-wages,
   s.enforcers+wages-operationCost⟩

def FeasibleSettlement (s : Stocks)
    (extraction fine wages operationCost participationCost : Int) : Prop :=
  0 ≤ s.residents ∧ 0 ≤ s.ruler ∧ 0 ≤ s.enforcers ∧
  0 ≤ extraction ∧ 0 ≤ fine ∧ 0 ≤ wages ∧ 0 ≤ operationCost ∧ 0 ≤ participationCost ∧
  extraction+fine+participationCost ≤ s.residents ∧
  wages ≤ s.ruler+extraction+fine ∧ operationCost ≤ s.enforcers+wages

theorem internalExtractionFinesAndWagesAreTransfers (s : Stocks)
    (extraction fine wages : Int) :
    stockTotal (settle s extraction fine wages 0 0) = stockTotal s := by
  dsimp [stockTotal, settle]
  omega

theorem paidResistanceResourceLedger (s : Stocks)
    (extraction fine wages operationCost participationCost : Int) :
    stockTotal (settle s extraction fine wages operationCost participationCost) =
      stockTotal s-(operationCost+participationCost) := by
  dsimp [stockTotal, settle]
  omega

theorem feasibleSettlementPreservesNonnegativeStocks (s : Stocks)
    (extraction fine wages operationCost participationCost : Int)
    (h : FeasibleSettlement s extraction fine wages operationCost participationCost) :
    0 ≤ (settle s extraction fine wages operationCost participationCost).residents ∧
    0 ≤ (settle s extraction fine wages operationCost participationCost).ruler ∧
    0 ≤ (settle s extraction fine wages operationCost participationCost).enforcers := by
  unfold FeasibleSettlement at h
  dsimp [settle]
  omega

theorem nonnegativeConsumptionCannotIncreaseTotalResources (s : Stocks)
    (extraction fine wages operationCost participationCost : Int)
    (ho : 0 ≤ operationCost) (hp : 0 ≤ participationCost) :
    stockTotal (settle s extraction fine wages operationCost participationCost) ≤ stockTotal s := by
  rw [paidResistanceResourceLedger]
  omega

theorem noTreasuryOrReceiptsCannotFundPositivePayroll (s : Stocks)
    (wages operationCost participationCost : Int)
    (h : FeasibleSettlement s 0 0 wages operationCost participationCost)
    (hempty : s.ruler = 0) : wages = 0 := by
  unfold FeasibleSettlement at h
  omega

end Resistance
