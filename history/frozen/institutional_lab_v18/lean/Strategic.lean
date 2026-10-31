import Conflict

/-!
Conditional strategic-choice and bilateral commitment bounds.
Integer numerators share a positive scale where expected utility is compared.
Stocks, transferable collateral, opportunity costs and subjective preferences
are deliberately distinct. These results do not verify executable behavior or
establish dynamic optimality, empirical calibration, or evolutionary stability.
-/
namespace Strategic

-- The accounting boundary includes both treasuries AND collateral held aside.
structure Escrow where
  bankA : Int
  bankB : Int
  heldA : Int
  heldB : Int
  deriving DecidableEq, Repr

def escrowTotal (e : Escrow) : Int := e.bankA+e.bankB+e.heldA+e.heldB

def NonnegativeEscrow (e : Escrow) : Prop :=
  0 ≤ e.bankA ∧ 0 ≤ e.bankB ∧ 0 ≤ e.heldA ∧ 0 ≤ e.heldB

def deposit (e : Escrow) (a b : Int) : Escrow :=
  ⟨e.bankA-a, e.bankB-b, e.heldA+a, e.heldB+b⟩

def refund (e : Escrow) : Escrow :=
  ⟨e.bankA+e.heldA, e.bankB+e.heldB, 0, 0⟩

-- A breaches: its collateral compensates B; B also recovers its own deposit.
def breachA (e : Escrow) : Escrow :=
  ⟨e.bankA, e.bankB+e.heldA+e.heldB, 0, 0⟩

theorem depositConservesEscrowInclusiveResources (e : Escrow) (a b : Int) :
    escrowTotal (deposit e a b) = escrowTotal e := by
  unfold escrowTotal deposit
  dsimp
  omega

theorem affordableDepositPreservesNonnegativeStocks (e : Escrow) (a b : Int)
    (he : NonnegativeEscrow e) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (haa : a ≤ e.bankA) (hbb : b ≤ e.bankB) :
    NonnegativeEscrow (deposit e a b) := by
  unfold NonnegativeEscrow deposit at *
  dsimp
  omega

theorem positiveDepositReducesLiquidButNotTotalResources (e : Escrow) (a b : Int)
    (h : 0 < a+b) :
    (deposit e a b).bankA+(deposit e a b).bankB < e.bankA+e.bankB ∧
      escrowTotal (deposit e a b) = escrowTotal e := by
  constructor
  · dsimp [deposit]; omega
  · exact depositConservesEscrowInclusiveResources e a b

theorem refundConservesEscrowInclusiveResources (e : Escrow) :
    escrowTotal (refund e) = escrowTotal e := by
  unfold escrowTotal refund
  dsimp
  omega

theorem refundAfterDepositRestoresLiquidStocks (e : Escrow) (a b : Int)
    (ha : e.heldA = 0) (hb : e.heldB = 0) : refund (deposit e a b) = e := by
  cases e
  simp_all [refund, deposit]

theorem breachTransfersRatherThanDestroysCollateral (e : Escrow) :
    escrowTotal (breachA e) = escrowTotal e := by
  unfold escrowTotal breachA
  dsimp
  omega

theorem breachCostRelativeToHonorIsOffendersCollateral (e : Escrow) :
    (refund e).bankA-(breachA e).bankA = e.heldA ∧
      (breachA e).bankB-(refund e).bankB = e.heldA := by
  dsimp [refund, breachA]
  omega

theorem settlementsPreserveNonnegativeStocks (e : Escrow)
    (he : NonnegativeEscrow e) :
    NonnegativeEscrow (refund e) ∧ NonnegativeEscrow (breachA e) := by
  unfold NonnegativeEscrow refund breachA at *
  dsimp
  omega

theorem settledCollateralCannotBePaidTwice (e : Escrow) :
    refund (refund e) = refund e ∧ breachA (breachA e) = breachA e := by
  simp [refund, breachA]

-- The peaceful alternative is real forgone output, not an added resource loss.
-- As in Conflict.Raid, these are expected-return numerators over r.scale.
def raidAdvantage (r : Conflict.Raid) (peacefulReturn : Int) : Int :=
  Conflict.raidReturn r-r.scale*peacefulReturn

theorem raidBeatsProductionIffExpectedLootCoversAllCosts
    (r : Conflict.Raid) (peacefulReturn : Int) :
    0 < raidAdvantage r peacefulReturn ↔
      r.scale*(r.attemptCost+peacefulReturn)+(r.scale-r.success)*r.failureLoss <
        r.success*r.loot := by
  unfold raidAdvantage Conflict.raidReturn
  rw [Int.mul_add]
  omega

theorem betterPeacefulReturnWeaklyReducesRaidAdvantage
    (r : Conflict.Raid) (low high : Int) (hq : 0 ≤ r.scale) (h : low ≤ high) :
    raidAdvantage r high ≤ raidAdvantage r low := by
  have hm := Int.mul_le_mul_of_nonneg_left h hq
  unfold raidAdvantage
  omega

theorem profitableRaidCanLoseToPeacefulProduction :
    let r : Conflict.Raid := ⟨10, 10, 5, 2, 0⟩
    Conflict.ValidRaid r ∧ 0 < Conflict.raidReturn r ∧ raidAdvantage r 4 < 0 := by
  unfold Conflict.ValidRaid
  decide

-- futureLoss is an expected-value numerator; bond is transferable resource.
-- Comparable material values are assumed; probability and horizon are inputs.
def materialBreachAdvantage (r : Conflict.Raid)
    (peacefulReturn bond futureLoss : Int) : Int :=
  raidAdvantage r peacefulReturn-r.scale*bond-futureLoss

def subjectiveAdvantage (material preference beliefError : Int) : Int :=
  material+preference+beliefError

theorem materialHonorIffBondAndContinuationCoverRaidAdvantage
    (r : Conflict.Raid) (peacefulReturn bond futureLoss : Int) :
    materialBreachAdvantage r peacefulReturn bond futureLoss ≤ 0 ↔
      raidAdvantage r peacefulReturn ≤ r.scale*bond+futureLoss := by
  unfold materialBreachAdvantage
  omega

theorem materialBreachIffRaidAdvantageExceedsBondAndContinuation
    (r : Conflict.Raid) (peacefulReturn bond futureLoss : Int) :
    0 < materialBreachAdvantage r peacefulReturn bond futureLoss ↔
      r.scale*bond+futureLoss < raidAdvantage r peacefulReturn := by
  unfold materialBreachAdvantage
  omega

theorem increasingBondCannotIncreaseMaterialBreachAdvantage
    (r : Conflict.Raid) (peacefulReturn low high futureLoss : Int)
    (hq : 0 ≤ r.scale) (hb : low ≤ high) :
    materialBreachAdvantage r peacefulReturn high futureLoss ≤
      materialBreachAdvantage r peacefulReturn low futureLoss := by
  have hm := Int.mul_le_mul_of_nonneg_left hb hq
  unfold materialBreachAdvantage
  omega

theorem bondCannotDeterArbitrarilyLargeRaidAdvantage
    (r : Conflict.Raid) (peacefulReturn bond futureLoss : Int)
    (h : r.scale*bond+futureLoss < raidAdvantage r peacefulReturn) :
    0 < materialBreachAdvantage r peacefulReturn bond futureLoss := by
  exact (materialBreachIffRaidAdvantageExceedsBondAndContinuation
    r peacefulReturn bond futureLoss).2 h

theorem subjectiveBreachIffPreferenceAndBeliefOffsetMaterialLoss
    (material preference beliefError : Int) :
    0 < subjectiveAdvantage material preference beliefError ↔
      -material < preference+beliefError := by
  unfold subjectiveAdvantage
  omega

theorem materiallyDeterredBreachCanBeSubjectivelyPreferred :
    (-3 : Int) < 0 ∧ 0 < subjectiveAdvantage (-3) 5 0 := by decide

theorem subjectiveRestraintCanRejectMateriallyProfitableBreach :
    (3 : Int) > 0 ∧ subjectiveAdvantage 3 (-5) 0 < 0 := by decide

-- Acceptance and subsequent compliance are different comparisons. Each party
-- independently compares expected protection with liquidity/opportunity cost.
def agreementAdvantage (protectionBenefit liquidityCost : Int) : Int :=
  protectionBenefit-liquidityCost

def BilateralMateriallyAcceptable (benefitA costA benefitB costB : Int) : Prop :=
  0 ≤ agreementAdvantage benefitA costA ∧ 0 ≤ agreementAdvantage benefitB costB

theorem bilateralAgreementIffBothParticipationConstraints
    (benefitA costA benefitB costB : Int) :
    BilateralMateriallyAcceptable benefitA costA benefitB costB ↔
      costA ≤ benefitA ∧ costB ≤ benefitB := by
  unfold BilateralMateriallyAcceptable agreementAdvantage
  omega

theorem jointAgreementSurplusDoesNotEnsureBilateralAcceptance :
    0 < agreementAdvantage 8 1+agreementAdvantage 1 3 ∧
      ¬ BilateralMateriallyAcceptable 8 1 1 3 := by
  unfold BilateralMateriallyAcceptable
  decide

theorem subjectiveAgreementNeedNotBeMateriallyAcceptable :
    agreementAdvantage 1 3 < 0 ∧
      0 < subjectiveAdvantage (agreementAdvantage 1 3) 3 0 := by decide

theorem initialParticipationDoesNotEnsureLaterCompliance :
    let r : Conflict.Raid := ⟨10, 10, 9, 1, 0⟩
    BilateralMateriallyAcceptable 4 1 4 1 ∧
      0 < materialBreachAdvantage r 1 2 0 := by
  unfold BilateralMateriallyAcceptable
  decide

-- A bound must concern the decision-relevant payoff GAP, not merely one payoff.
def ErrorWithin (truth estimate radius : Int) : Prop :=
  0 ≤ radius ∧ truth-radius ≤ estimate ∧ estimate ≤ truth+radius

theorem estimateAboveErrorBoundHasPositiveTrueAdvantage (truth estimate radius : Int)
    (h : ErrorWithin truth estimate radius) (hp : radius < estimate) :
    0 < truth := by
  unfold ErrorWithin at h
  omega

theorem estimateBelowNegativeErrorBoundHasNonpositiveTrueAdvantage
    (truth estimate radius : Int) (h : ErrorWithin truth estimate radius)
    (hn : estimate ≤ -radius) : truth ≤ 0 := by
  unfold ErrorWithin at h
  omega

theorem falsePositiveDecisionMustLieInsideErrorMargin (truth estimate radius : Int)
    (h : ErrorWithin truth estimate radius) (ht : truth ≤ 0) (he : 0 < estimate) :
    0 < estimate ∧ estimate ≤ radius := by
  unfold ErrorWithin at h
  omega

theorem falseNegativeDecisionMustLieInsideErrorMargin (truth estimate radius : Int)
    (h : ErrorWithin truth estimate radius) (ht : 0 < truth) (he : estimate ≤ 0) :
    -radius < estimate ∧ estimate ≤ 0 := by
  unfold ErrorWithin at h
  omega

theorem twoPayoffErrorBoundsAddForTheirDifference
    (truthA estimateA radiusA truthB estimateB radiusB : Int)
    (ha : ErrorWithin truthA estimateA radiusA)
    (hb : ErrorWithin truthB estimateB radiusB) :
    ErrorWithin (truthA-truthB) (estimateA-estimateB) (radiusA+radiusB) := by
  unfold ErrorWithin at *
  omega

theorem boundedErrorCanReverseDecisionNearZero :
    ErrorWithin (-1) 1 2 ∧ (-1 : Int) < 0 ∧ (0 : Int) < 1 := by
  unfold ErrorWithin
  decide

-- Choosing a pointwise best immediate action is not a dynamic-optimality proof.
def horizonAdvantage (immediate continuation : Int) : Int := immediate+continuation

theorem immediateChoiceCanLoseAfterContinuation :
    (3 : Int) > 0 ∧ horizonAdvantage 3 (-5) < 0 := by decide

theorem continuationBoundPreservesStrictAdvantage (immediate continuation bound : Int)
    (hc : -bound ≤ continuation) (hi : bound < immediate) :
    0 < horizonAdvantage immediate continuation := by
  unfold horizonAdvantage
  omega

-- An explicit three-person strict-majority rule. It is authorization, not a
-- statement that dissenters consent or that preferences measure social welfare.
def yesCount (a b c : Bool) : Nat :=
  (if a then 1 else 0)+(if b then 1 else 0)+(if c then 1 else 0)

def MajorityAuthorizes (a b c : Bool) : Prop := 2 ≤ yesCount a b c

def UnanimousConsent (a b c : Bool) : Prop := a = true ∧ b = true ∧ c = true

theorem unanimousConsentAuthorizesMajority (a b c : Bool)
    (h : UnanimousConsent a b c) : MajorityAuthorizes a b c := by
  rcases h with ⟨rfl, rfl, rfl⟩
  unfold MajorityAuthorizes
  decide

theorem authorizedMajorityNeedNotBeUnanimous :
    MajorityAuthorizes true true false ∧ ¬ UnanimousConsent true true false := by
  unfold MajorityAuthorizes UnanimousConsent
  decide

theorem oneSupporterCannotAuthorizeThreePersonMajority :
    ¬ MajorityAuthorizes true false false := by
  unfold MajorityAuthorizes
  decide

end Strategic
