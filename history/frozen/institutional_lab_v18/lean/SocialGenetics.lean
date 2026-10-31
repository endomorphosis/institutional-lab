import Coevolution
import Resistance

/-!
Conditional bounds for abstract inherited social traits. All probabilities are
exact scaled integers; no human gene, ethnicity or clinical diagnosis is modeled.
The help equation mirrors a stated mechanism, not the complete Python program.
The marker payoff game below is an additional explicit analytical assumption,
not a fitted fitness equation, an ESS theorem or a prediction of group conflict.
-/
namespace SocialGenetics

structure HelpGate where
  expression : Int
  help : Int
  recognition : Int
  strength : Int
  matched : Int
  deriving Repr

def gateNumerator (g : HelpGate) : Int :=
  g.expression*g.help*g.recognition*g.strength*g.matched

def gateDenominator (scale : Int) : Int := scale*scale*scale*scale*scale

def ValidGate (scale : Int) (g : HelpGate) : Prop :=
  0 ≤ g.expression ∧ g.expression ≤ scale ∧
  0 ≤ g.help ∧ g.help ≤ scale ∧
  0 ≤ g.recognition ∧ g.recognition ≤ scale ∧
  0 ≤ g.strength ∧ g.strength ≤ scale ∧
  0 ≤ g.matched ∧ g.matched ≤ scale

-- p + (1-p)*q, represented over baselineScale*gateScale, without division.
def boostedHelp (baselineScale baseline gateScale gate : Int) : Int :=
  baseline*gateScale+(baselineScale-baseline)*gate

def conditionalHelp (scale baseline : Int) (g : HelpGate) : Int :=
  boostedHelp scale baseline (gateDenominator scale) (gateNumerator g)

theorem productProbabilityBounds (a b aScale bScale : Int)
    (ha : 0 ≤ a) (has : a ≤ aScale) (hb : 0 ≤ b) (hbs : b ≤ bScale) :
    0 ≤ a*b ∧ a*b ≤ aScale*bScale := by
  constructor
  · exact Int.mul_nonneg ha hb
  · exact Int.le_trans (Int.mul_le_mul_of_nonneg_right has hb)
      (Int.mul_le_mul_of_nonneg_left hbs (by omega))

theorem fiveFactorGateIsProbability (scale : Int) (g : HelpGate)
    (h : ValidGate scale g) :
    0 ≤ gateNumerator g ∧ gateNumerator g ≤ gateDenominator scale := by
  rcases h with ⟨he, hes, hh, hhs, hr, hrs, hs, hss, hm, hms⟩
  have h2 := productProbabilityBounds _ _ _ _ he hes hh hhs
  have h3 := productProbabilityBounds _ _ _ _ h2.1 h2.2 hr hrs
  have h4 := productProbabilityBounds _ _ _ _ h3.1 h3.2 hs hss
  exact productProbabilityBounds _ _ _ _ h4.1 h4.2 hm hms

theorem helpDenominatorPositive (scale : Int) (hs : 0 < scale) :
    0 < scale*gateDenominator scale := by
  exact Int.mul_pos hs (Int.mul_pos (Int.mul_pos (Int.mul_pos (Int.mul_pos hs hs) hs) hs) hs)

theorem boostedHelpBounds (scale baseline gateScale gate : Int)
    (hp : 0 ≤ baseline) (hps : baseline ≤ scale)
    (hg : 0 ≤ gate) (hgs : gate ≤ gateScale) :
    0 ≤ boostedHelp scale baseline gateScale gate ∧
      boostedHelp scale baseline gateScale gate ≤ scale*gateScale := by
  have h1 := Int.mul_nonneg hp (show 0 ≤ gateScale by omega)
  have h2 := Int.mul_nonneg (show 0 ≤ scale-baseline by omega) hg
  have h3 := Int.mul_nonneg (show 0 ≤ scale-baseline by omega)
    (show 0 ≤ gateScale-gate by omega)
  unfold boostedHelp
  simp only [Int.sub_mul, Int.mul_sub] at h2 h3 ⊢
  omega

theorem conditionalHelpBounds (scale baseline : Int) (g : HelpGate)
    (hp : 0 ≤ baseline) (hps : baseline ≤ scale) (hg : ValidGate scale g) :
    0 ≤ conditionalHelp scale baseline g ∧
      conditionalHelp scale baseline g ≤ scale*gateDenominator scale := by
  have h := fiveFactorGateIsProbability scale g hg
  exact boostedHelpBounds _ _ _ _ hp hps h.1 h.2

theorem helpBoostIsNonnegative (scale baseline gateScale gate : Int)
    (hps : baseline ≤ scale) (hg : 0 ≤ gate) :
    baseline*gateScale ≤ boostedHelp scale baseline gateScale gate := by
  have h := Int.mul_nonneg (show 0 ≤ scale-baseline by omega) hg
  unfold boostedHelp
  omega

theorem strongerGateCannotLowerHelp (scale baseline gateScale low high : Int)
    (hp : baseline ≤ scale) (hg : low ≤ high) :
    boostedHelp scale baseline gateScale low ≤ boostedHelp scale baseline gateScale high := by
  have h := Int.mul_le_mul_of_nonneg_left hg (show 0 ≤ scale-baseline by omega)
  unfold boostedHelp
  omega

theorem zeroExpressionRemovesHelpBoost (scale baseline : Int) (g : HelpGate)
    (he : g.expression = 0) :
    conditionalHelp scale baseline g = baseline*gateDenominator scale := by
  simp [conditionalHelp, boostedHelp, gateNumerator, he]

theorem absenceOfHelpOrRecognitionRemovesBoost (scale baseline : Int) (g : HelpGate)
    (h : g.help = 0 ∨ g.recognition = 0) :
    conditionalHelp scale baseline g = baseline*gateDenominator scale := by
  rcases h with hh | hr <;> simp [conditionalHelp, boostedHelp, gateNumerator, *]

theorem saturatedBaselineCannotBeBoosted (scale : Int) (g : HelpGate) :
    conditionalHelp scale scale g = scale*gateDenominator scale := by
  simp [conditionalHelp, boostedHelp]

-- This is the EXPECTATION of symmetric cue-match error, not a realized cached
-- draw. A recipient's helping allele is deliberately not consulted.
structure Recipient where
  cue : Bool
  helpingAllele : Bool
  ancestryTag : Nat
  deriving Repr

def expectedMatch (scale error : Int) (actorCue : Bool) (target : Recipient) : Int :=
  if actorCue = target.cue then scale-error else error

def targetHelp (scale baseline error : Int) (g : HelpGate)
    (actorCue : Bool) (target : Recipient) : Int :=
  conditionalHelp scale baseline {g with matched := expectedMatch scale error actorCue target}

theorem equalCuesMakeFalsebeardIndistinguishable
    (scale baseline error : Int) (g : HelpGate) (actorCue : Bool)
    (helper falsebeard : Recipient) (hc : helper.cue = falsebeard.cue) :
    targetHelp scale baseline error g actorCue helper =
      targetHelp scale baseline error g actorCue falsebeard := by
  simp [targetHelp, expectedMatch, hc]

theorem recognitionErrorHelpGap (scale baseline error : Int) (g : HelpGate) :
    conditionalHelp scale baseline {g with matched := scale-error}-
      conditionalHelp scale baseline {g with matched := error} =
      (scale-baseline)*g.expression*g.help*g.recognition*g.strength*(scale-2*error) := by
  have ht : 2*error = error+error := by omega
  rw [ht]
  simp only [conditionalHelp, boostedHelp, gateNumerator]
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem informativeRecognitionIffMatchingCueGetsMoreHelp
    (scale baseline error : Int) (g : HelpGate)
    (hb : baseline < scale) (he : 0 < g.expression) (hh : 0 < g.help)
    (hr : 0 < g.recognition) (hs : 0 < g.strength) :
    conditionalHelp scale baseline {g with matched := error} <
      conditionalHelp scale baseline {g with matched := scale-error} ↔ 2*error < scale := by
  have hg := recognitionErrorHelpGap scale baseline error g
  have hp : 0 < (scale-baseline)*g.expression*g.help*g.recognition*g.strength :=
    Int.mul_pos (Int.mul_pos (Int.mul_pos (Int.mul_pos (by omega) he) hh) hr) hs
  have hc := ResourceSelection.commonPositiveScalingPreservesInvasion
    0 (scale-2*error) _ hp
  simp only [Int.mul_zero] at hc
  omega

-- Auxiliary conditional payoff game. Payoffs are numerators over scale^3:
-- expression/scale * [benefit * association/scale * (1-2*error/scale)
--                    - helpingCost - recognitionCost].
-- The return to correlated helping is ASSUMED, not inferred from a marker.
-- association may be zero or signed. Shared marker/baseline costs cancel.
structure MarkerContest where
  scale : Int
  expression : Int
  error : Int
  association : Int
  benefit : Int
  helpingCost : Int
  recognitionCost : Int
  deriving Repr

def helperAdvantage (m : MarkerContest) : Int :=
  m.expression*(m.benefit*m.association*(m.scale-2*m.error)-
    m.scale*m.scale*(m.helpingCost+m.recognitionCost))

theorem helperBeatsFalsebeardIffConditionalReturnCoversCosts
    (m : MarkerContest) (he : 0 < m.expression) :
    0 < helperAdvantage m ↔
      m.scale*m.scale*(m.helpingCost+m.recognitionCost) <
        m.benefit*m.association*(m.scale-2*m.error) := by
  have h := ResourceSelection.commonPositiveScalingPreservesInvasion 0
    (m.benefit*m.association*(m.scale-2*m.error)-
      m.scale*m.scale*(m.helpingCost+m.recognitionCost)) m.expression he
  simp only [Int.mul_zero] at h
  unfold helperAdvantage
  omega

theorem falsebeardBeatsHelperIffConditionalCostsExceedReturn
    (m : MarkerContest) (he : 0 < m.expression) :
    helperAdvantage m < 0 ↔
      m.benefit*m.association*(m.scale-2*m.error) <
        m.scale*m.scale*(m.helpingCost+m.recognitionCost) := by
  have h := ResourceSelection.commonPositiveScalingPreservesInvasion
    (m.benefit*m.association*(m.scale-2*m.error)-
      m.scale*m.scale*(m.helpingCost+m.recognitionCost)) 0 m.expression he
  simp only [Int.mul_zero] at h
  unfold helperAdvantage
  omega

theorem noAssociationWithPositiveCostsFavorsFalsebeard
    (m : MarkerContest) (hs : 0 < m.scale) (he : 0 < m.expression)
    (ha : m.association = 0) (hc : 0 < m.helpingCost+m.recognitionCost) :
    helperAdvantage m < 0 := by
  apply (falsebeardBeatsHelperIffConditionalCostsExceedReturn m he).2
  rw [ha]
  simp only [Int.mul_zero, Int.zero_mul]
  exact Int.mul_pos (Int.mul_pos hs hs) hc

-- Reuse Coevolution's exact table identity; do NOT duplicate an inheritance
-- or linkage theorem. Here the game's association numerator is explicitly the
-- table's linkage numerator, with a common externally specified scale.
theorem reciprocalExchangeChangesConditionalReturn
    (m : MarkerContest) (h : Coevolution.HaplotypeCounts) (exchanged : Int) :
    helperAdvantage {m with association := Coevolution.linkageNumerator h}-
      helperAdvantage {m with association :=
        Coevolution.linkageNumerator (Coevolution.reciprocalExchange h exchanged)} =
      m.expression*m.benefit*(m.scale-2*m.error)*exchanged*Coevolution.haplotypeTotal h := by
  unfold helperAdvantage
  rw [Coevolution.reciprocalExchangeLinkageIdentity]
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem exchangeWeaklyReducesConditionalHelperAdvantage
    (m : MarkerContest) (h : Coevolution.HaplotypeCounts) (exchanged : Int)
    (he : 0 ≤ m.expression) (hb : 0 ≤ m.benefit) (hr : 2*m.error ≤ m.scale)
    (hx : 0 ≤ exchanged) (hn : 0 ≤ Coevolution.haplotypeTotal h) :
    helperAdvantage {m with association :=
      Coevolution.linkageNumerator (Coevolution.reciprocalExchange h exchanged)} ≤
      helperAdvantage {m with association := Coevolution.linkageNumerator h} := by
  have hi := reciprocalExchangeChangesConditionalReturn m h exchanged
  have hp := Int.mul_nonneg (Int.mul_nonneg (Int.mul_nonneg
    (Int.mul_nonneg he hb) (show 0 ≤ m.scale-2*m.error by omega)) hx) hn
  omega

theorem costlyHelperCanBeatFalsebeardButNotAtEveryAssociation :
    let linked : MarkerContest := ⟨10,10,1,8,10,2,1⟩
    0 < linked.helpingCost ∧ 0 < linked.recognitionCost ∧
      0 < helperAdvantage linked ∧
      helperAdvantage {linked with association := 2} < 0 ∧
      helperAdvantage {linked with error := 4} < 0 := by decide

-- Individual exploitation changes a proposed utility score, not success odds.
-- expression, exploitation, recognition and match use scale as denominator;
-- strength is a utility coefficient. This is complementary cue targeting.
def exploitationIncrement (scale strength expression exploitation recognition matched : Int) : Int :=
  strength*expression*exploitation*recognition*(scale-matched)

theorem zeroExpressionOrRecognitionRemovesExploitationIncrement
    (scale strength expression exploitation recognition matched : Int)
    (h : expression = 0 ∨ recognition = 0) :
    exploitationIncrement scale strength expression exploitation recognition matched = 0 := by
  rcases h with he | hr <;> simp [exploitationIncrement, *]

theorem informativeCueErrorTargetsExploitationAtNonmatchingCues
    (scale error strength expression exploitation recognition : Int)
    (hs : 0 < strength) (he : 0 < expression)
    (hx : 0 < exploitation) (hr : 0 < recognition) :
    exploitationIncrement scale strength expression exploitation recognition (scale-error) <
      exploitationIncrement scale strength expression exploitation recognition error ↔
      2*error < scale := by
  unfold exploitationIncrement
  have hp := Int.mul_pos (Int.mul_pos (Int.mul_pos hs he) hx) hr
  have h := ResourceSelection.commonPositiveScalingPreservesInvasion
    (scale-(scale-error)) (scale-error) _ hp
  omega

-- Resistance changes the value of preventing an observed burden, not an
-- unconditional expressive reward. Holding others' actions fixed, the value
-- is multiplied by the actor's marginal success probability.
theorem resistanceBenefitIncrementIsMultipliedByPivotality
    (p : Resistance.Participation) (increment : Int) :
    Resistance.marginalUtility {p with publicBenefit := p.publicBenefit+increment}-
      Resistance.marginalUtility p = (p.pJoin-p.pAbstain)*increment := by
  unfold Resistance.marginalUtility
  simp only [Int.mul_add]
  omega

theorem nonpivotalResistanceGetsNoPrivateParticipationIncrement
    (p : Resistance.Participation) (increment : Int) (hp : p.pJoin = p.pAbstain) :
    Resistance.marginalUtility {p with publicBenefit := p.publicBenefit+increment} =
      Resistance.marginalUtility p := by
  have h := resistanceBenefitIncrementIsMultipliedByPivotality p increment
  have hz : (p.pJoin-p.pAbstain)*increment = 0 := by rw [hp]; simp
  rw [hz] at h
  omega

theorem increasedBurdenBenefitWeaklyEncouragesPivotalResistance
    (p : Resistance.Participation) (increment : Int)
    (hp : p.pAbstain ≤ p.pJoin) (hi : 0 ≤ increment) :
    Resistance.marginalUtility p ≤
      Resistance.marginalUtility {p with publicBenefit := p.publicBenefit+increment} := by
  have h := resistanceBenefitIncrementIsMultipliedByPivotality p increment
  have hn := Int.mul_nonneg (show 0 ≤ p.pJoin-p.pAbstain by omega) hi
  omega

-- Probability numerators over scale; defense is charged its actual resource
-- cost. This utility calculation alone supplies no reproductive-fitness map.
def paidDefenseUtility (scale oldSuccess newSuccess lossBenefit actualCost : Int) : Int :=
  (oldSuccess-newSuccess)*lossBenefit-scale*actualCost

theorem paidDefenseProfitableIffAvoidedLossCoversActualCost
    (scale oldSuccess newSuccess lossBenefit actualCost : Int) :
    0 < paidDefenseUtility scale oldSuccess newSuccess lossBenefit actualCost ↔
      scale*actualCost < (oldSuccess-newSuccess)*lossBenefit := by
  unfold paidDefenseUtility
  omega

theorem defenseWithoutSuccessReductionCannotCoverPositiveCost
    (scale oldSuccess newSuccess lossBenefit actualCost : Int)
    (hs : 0 < scale) (hp : oldSuccess ≤ newSuccess)
    (hb : 0 ≤ lossBenefit) (hc : 0 < actualCost) :
    paidDefenseUtility scale oldSuccess newSuccess lossBenefit actualCost < 0 := by
  have hn := Int.mul_nonneg (show 0 ≤ newSuccess-oldSuccess by omega) hb
  have hc' := Int.mul_pos hs hc
  unfold paidDefenseUtility
  simp only [Int.sub_mul] at hn ⊢
  omega

-- A franchise aggregates actual individual scores, not an inherited "state
-- genome". Scores can include inherited dispositions and observed material
-- interests; membership and weights remain separate institutional inputs.
structure Ballot where
  weight : Nat
  score : Int
  deriving Repr

def totalWeight : List Ballot → Nat
  | [] => 0
  | b::bs => b.weight+totalWeight bs

def yesWeight : List Ballot → Nat
  | [] => 0
  | b::bs => (if 0 < b.score then b.weight else 0)+yesWeight bs

def authorized (bs : List Ballot) : Prop :=
  0 < totalWeight bs ∧ totalWeight bs < 2*yesWeight bs

instance (bs : List Ballot) : Decidable (authorized bs) := inferInstanceAs (Decidable (_ ∧ _))

theorem zeroWeightConstituentCannotChangeAuthorization
    (bs : List Ballot) (score : Int) :
    authorized (⟨0,score⟩::bs) ↔ authorized bs := by
  simp [authorized, totalWeight, yesWeight]

theorem sameVotesAndWeightsGiveSameAuthorization
    (bs cs : List Ballot)
    (ht : totalWeight bs = totalWeight cs) (hy : yesWeight bs = yesWeight cs) :
    authorized bs ↔ authorized cs := by
  simp [authorized, ht, hy]

theorem equalScoresDifferentFranchiseCanReverseAuthorization :
    let residentFranchise : List Ballot := [⟨1,1⟩,⟨1,-1⟩,⟨1,-1⟩]
    let shareholderFranchise : List Ballot := [⟨6,1⟩,⟨2,-1⟩,⟨2,-1⟩]
    ¬ authorized residentFranchise ∧ authorized shareholderFranchise := by decide

theorem aTieOrEmptyFranchiseDoesNotAuthorize (bs : List Ballot)
    (h : 2*yesWeight bs ≤ totalWeight bs) : ¬ authorized bs := by
  unfold authorized
  omega

-- A phenotype is one input to a score; it is not the ballot or institution.
def expressedScore (baseline expression disposition : Int) : Int :=
  baseline+expression*disposition

theorem samePhenotypeNeedNotGiveSameIndividualVote :
    0 < expressedScore 1 1 1 ∧ ¬ (0 < expressedScore (-3) 1 1) := by decide

-- Zero expression implies neutral one-step inheritance only IF genotype has
-- no other direct fitness path and the environment, fitness map and sampling
-- kernel are held fixed. This does not assert equal stochastic trajectories.
theorem zeroExpressionIsNeutralUnderGenotypeBlindFitness
    (N k baseline focalEffect residentEffect : Int) (fitness : Int → Int) :
    Coevolution.upMass N k (fitness (expressedScore baseline 0 focalEffect)) =
      Coevolution.downMass N k (fitness (expressedScore baseline 0 residentEffect)) := by
  simp [expressedScore, Coevolution.upMass, Coevolution.downMass]

theorem inheritedResistanceUtilityGainCanCoincideWithNegativeAlleleDrift :
    let p : Resistance.Participation := ⟨10,8,3,10,1,2,2,3,1⟩
    Resistance.ValidParticipation p ∧ 0 < Resistance.marginalUtility p ∧
      0 < Coevolution.transitionDenom 10 1 1 2 ∧
      Coevolution.upMass 10 1 1 < Coevolution.downMass 10 1 2 := by
  unfold Resistance.ValidParticipation
  decide

end SocialGenetics
