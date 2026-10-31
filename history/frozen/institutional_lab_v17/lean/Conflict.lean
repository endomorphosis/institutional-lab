import Std

/-!
Exact accounting and incentive bounds for conflict and signal-based cooperation.
These are deliberately small, model-generic integer/rational-grid propositions.
They do not verify the simulator, infer human group differences, or establish
an evolutionary stable strategy, a political optimum, or ecological cycles.
-/
namespace Conflict

-- A transfer reallocates stock; paid costs and destruction leave this ledger.
def attackerAfter (stock loot attackCost : Int) : Int := stock+loot-attackCost
def victimAfter (stock loot defenseCost destruction : Int) : Int :=
  stock-loot-defenseCost-destruction

theorem theftTransferConservesTotal (attacker victim loot : Int) :
    attackerAfter attacker loot 0 + victimAfter victim loot 0 0 =
      attacker+victim := by
  unfold attackerAfter victimAfter
  omega

theorem conflictLedgerIdentity (attacker victim loot attackCost defenseCost destruction : Int) :
    attackerAfter attacker loot attackCost +
      victimAfter victim loot defenseCost destruction =
      attacker+victim-(attackCost+defenseCost+destruction) := by
  unfold attackerAfter victimAfter
  omega

theorem nonnegativeConflictCostsCannotIncreaseTotal
    (attacker victim loot attackCost defenseCost destruction : Int)
    (ha : 0 ≤ attackCost) (hd : 0 ≤ defenseCost) (hx : 0 ≤ destruction) :
    attackerAfter attacker loot attackCost +
      victimAfter victim loot defenseCost destruction ≤ attacker+victim := by
  rw [conflictLedgerIdentity]
  omega

theorem positiveConflictCostsStrictlyReduceTotal
    (attacker victim loot attackCost defenseCost destruction : Int)
    (h : 0 < attackCost+defenseCost+destruction) :
    attackerAfter attacker loot attackCost +
      victimAfter victim loot defenseCost destruction < attacker+victim := by
  rw [conflictLedgerIdentity]
  omega

theorem feasibleConflictPreservesNonnegativeStocks
    (attacker victim loot attackCost defenseCost destruction : Int)
    (hl : 0 ≤ loot) (ha : attackCost ≤ attacker)
    (hv : loot+defenseCost+destruction ≤ victim) :
    0 ≤ attackerAfter attacker loot attackCost ∧
      0 ≤ victimAfter victim loot defenseCost destruction := by
  unfold attackerAfter victimAfter
  omega

-- One raid, versus abstention with payoff zero. p/q is success probability;
-- success gets loot, every attempt pays cost, failure additionally pays loss.
-- The return is stored as a numerator with common positive denominator q.
structure Raid where
  scale : Int
  success : Int
  loot : Int
  attemptCost : Int
  failureLoss : Int
  deriving Repr

def ValidRaid (r : Raid) : Prop :=
  0 < r.scale ∧ 0 ≤ r.success ∧ r.success ≤ r.scale ∧
  0 ≤ r.loot ∧ 0 ≤ r.attemptCost ∧ 0 ≤ r.failureLoss

def raidReturn (r : Raid) : Int :=
  r.success*r.loot-r.scale*r.attemptCost-(r.scale-r.success)*r.failureLoss

theorem raidProfitableIffExpectedLootExceedsCosts (r : Raid) :
    0 < raidReturn r ↔
      r.scale*r.attemptCost+(r.scale-r.success)*r.failureLoss < r.success*r.loot := by
  unfold raidReturn
  omega

theorem raidDeterredIffExpectedCostsCoverLoot (r : Raid) :
    raidReturn r ≤ 0 ↔
      r.success*r.loot ≤ r.scale*r.attemptCost+(r.scale-r.success)*r.failureLoss := by
  unfold raidReturn
  omega

theorem noLootRaidNotProfitable (r : Raid) (h : ValidRaid r) (hl : r.loot = 0) :
    raidReturn r ≤ 0 := by
  rcases h with ⟨hq, _, hp, _, hc, hf⟩
  have hcost := Int.mul_nonneg (Int.le_of_lt hq) hc
  have hloss := Int.mul_nonneg (show 0 ≤ r.scale-r.success by omega) hf
  unfold raidReturn
  rw [hl]
  simp only [Int.mul_zero]
  omega

theorem reducingSuccessChangesReturn (r : Raid) (newSuccess : Int) :
    raidReturn r - raidReturn {r with success := newSuccess} =
      (r.success-newSuccess)*(r.loot+r.failureLoss) := by
  unfold raidReturn
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul]
  omega

theorem lowerSuccessCannotHelpRaider (r : Raid) (newSuccess : Int)
    (hp : newSuccess ≤ r.success) (hl : 0 ≤ r.loot) (hf : 0 ≤ r.failureLoss) :
    raidReturn {r with success := newSuccess} ≤ raidReturn r := by
  have hi := reducingSuccessChangesReturn r newSuccess
  have hn := Int.mul_nonneg (show 0 ≤ r.success-newSuccess by omega)
    (show 0 ≤ r.loot+r.failureLoss by omega)
  omega

-- Defense here only changes success probability; its own resource cost is
-- charged explicitly. This is not an assertion that every defense is useful.
def defenseReturn (scale before after loot defenseCost : Int) : Int :=
  (before-after)*loot-scale*defenseCost

theorem defenseWorthCostIffAvoidedLossExceedsCost
    (scale before after loot defenseCost : Int) :
    0 < defenseReturn scale before after loot defenseCost ↔
      scale*defenseCost < (before-after)*loot := by
  unfold defenseReturn
  omega

theorem costlyIneffectiveDefenseHasNegativeReturn
    (scale chance loot defenseCost : Int) (hq : 0 < scale) (hc : 0 < defenseCost) :
    defenseReturn scale chance chance loot defenseCost < 0 := by
  have hp := Int.mul_pos hq hc
  unfold defenseReturn
  simp only [Int.sub_self, Int.zero_mul, Int.zero_sub]
  omega

-- An unlinked badge can be copied without supplying the cooperative behavior.
-- Both receive the same pre-verification benefit. A recognized mimic loses
-- exclusionLoss with probability detection/scale; honest agents lose the same
-- amount with probability falsePositive/scale. Verification has its own cost.
structure SignalGame where
  scale : Int
  benefit : Int
  contributionCost : Int
  honestSignalCost : Int
  verificationCost : Int
  mimicCost : Int
  detection : Int
  falsePositive : Int
  exclusionLoss : Int
  deriving Repr

def ValidSignalGame (s : SignalGame) : Prop :=
  0 < s.scale ∧ 0 ≤ s.benefit ∧ 0 ≤ s.contributionCost ∧
  0 ≤ s.honestSignalCost ∧ 0 ≤ s.verificationCost ∧ 0 ≤ s.mimicCost ∧
  0 ≤ s.detection ∧ s.detection ≤ s.scale ∧
  0 ≤ s.falsePositive ∧ s.falsePositive ≤ s.scale ∧ 0 ≤ s.exclusionLoss

def honestReturn (s : SignalGame) : Int :=
  s.scale*(s.benefit-s.contributionCost-s.honestSignalCost-s.verificationCost)-
    s.falsePositive*s.exclusionLoss

def mimicReturn (s : SignalGame) : Int :=
  s.scale*(s.benefit-s.mimicCost)-s.detection*s.exclusionLoss

def savedCooperationCost (s : SignalGame) : Int :=
  s.contributionCost+s.honestSignalCost+s.verificationCost-s.mimicCost

theorem mimicPayoffGap (s : SignalGame) :
    mimicReturn s-honestReturn s =
      s.scale*savedCooperationCost s-(s.detection-s.falsePositive)*s.exclusionLoss := by
  unfold mimicReturn honestReturn savedCooperationCost
  simp only [Int.mul_sub, Int.mul_add, Int.sub_mul]
  omega

theorem mimicAdvantageIffSavedCostsExceedDetection (s : SignalGame) :
    honestReturn s < mimicReturn s ↔
      (s.detection-s.falsePositive)*s.exclusionLoss < s.scale*savedCooperationCost s := by
  have h := mimicPayoffGap s
  omega

theorem unlinkedUnverifiedMimicHasHigherPayoff (s : SignalGame)
    (hq : 0 < s.scale) (hd : s.detection = 0) (hfp : s.falsePositive = 0)
    (hv : s.verificationCost = 0)
    (hc : s.mimicCost < s.contributionCost+s.honestSignalCost) :
    honestReturn s < mimicReturn s := by
  apply (mimicAdvantageIffSavedCostsExceedDetection s).2
  have hsave : 0 < savedCooperationCost s := by
    unfold savedCooperationCost
    omega
  have hp := Int.mul_pos hq hsave
  rw [hd, hfp]
  simp only [Int.sub_self, Int.zero_mul]
  exact hp

theorem verificationBlocksMimicUnderExplicitBound (s : SignalGame)
    (h : s.scale*savedCooperationCost s ≤ (s.detection-s.falsePositive)*s.exclusionLoss) :
    mimicReturn s ≤ honestReturn s := by
  have hg := mimicPayoffGap s
  omega

theorem verificationReversesMimicUnderStrictBound (s : SignalGame)
    (h : s.scale*savedCooperationCost s < (s.detection-s.falsePositive)*s.exclusionLoss) :
    mimicReturn s < honestReturn s := by
  have hg := mimicPayoffGap s
  omega

theorem nondiscriminatingVerificationCannotBlockCheaperMimic (s : SignalGame)
    (hq : 0 < s.scale) (hs : 0 < savedCooperationCost s)
    (hd : s.detection ≤ s.falsePositive) (hl : 0 ≤ s.exclusionLoss) :
    honestReturn s < mimicReturn s := by
  apply (mimicAdvantageIffSavedCostsExceedDetection s).2
  have hp := Int.mul_pos hq hs
  have hn := Int.mul_nonneg (show 0 ≤ s.falsePositive-s.detection by omega) hl
  rw [Int.sub_mul] at hn
  rw [Int.sub_mul]
  omega

def unverifiedExample : SignalGame := ⟨10, 8, 3, 0, 0, 0, 0, 0, 8⟩
def verifiedExample : SignalGame := ⟨10, 8, 3, 0, 1, 0, 7, 1, 8⟩

theorem verificationCanReverseUnlinkedMimicAdvantage :
    ValidSignalGame unverifiedExample ∧ ValidSignalGame verifiedExample ∧
    honestReturn unverifiedExample < mimicReturn unverifiedExample ∧
    mimicReturn verifiedExample < honestReturn verifiedExample := by
  unfold ValidSignalGame honestReturn mimicReturn unverifiedExample verifiedExample
  decide

-- Predator/prey resource stocks, not a claim about population cycles. A raid
-- is an extraction from prey regeneration; the predator incurs a real cost.
def preyStockAfter (stock regeneration extraction : Int) : Int :=
  stock+regeneration-extraction

def predatorStockAfter (stock extraction predationCost : Int) : Int :=
  stock+extraction-predationCost

theorem preyNondeclineIffExtractionWithinRegeneration (stock regeneration extraction : Int) :
    stock ≤ preyStockAfter stock regeneration extraction ↔ extraction ≤ regeneration := by
  unfold preyStockAfter
  omega

theorem predationJointResourceBalance (predator prey regeneration extraction predationCost : Int) :
    predatorStockAfter predator extraction predationCost +
      preyStockAfter prey regeneration extraction =
      predator+prey+regeneration-predationCost := by
  unfold predatorStockAfter preyStockAfter
  omega

theorem sustainableProfitableExtractionRequiresRegenerationAboveCost
    (regeneration extraction predationCost : Int)
    (hs : extraction ≤ regeneration) (hp : predationCost < extraction) :
    predationCost < regeneration := by omega

theorem profitablePredationCanDepletePrey :
    (0 : Int) < predatorStockAfter 0 5 2 ∧
    preyStockAfter 10 2 5 < 10 ∧ 0 ≤ preyStockAfter 10 2 5 := by decide

theorem boundedExtractionPreservesNonnegativePrey
    (stock regeneration extraction : Int) (h : extraction ≤ stock+regeneration) :
    0 ≤ preyStockAfter stock regeneration extraction := by
  unfold preyStockAfter
  omega

end Conflict
