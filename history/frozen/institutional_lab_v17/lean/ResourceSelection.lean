import Std

/-!
Resource and multilevel-selection interpretation bounds.
Integer counts and cross-products encode exact rational-frequency comparisons;
there is no division or rounding. These are model-generic algebraic results,
not a refinement proof for the simulator or a theorem about human heredity.
-/
namespace ResourceSelection

structure FoodBudget where
  available : Int
  subsistence : Int
  enforcement : Int
  birthCost : Int
  births : Int
  deriving Repr

def Feasible (b : FoodBudget) : Prop :=
  0 ≤ b.subsistence ∧ 0 ≤ b.enforcement ∧ 0 < b.birthCost ∧ 0 ≤ b.births ∧
  b.subsistence + b.enforcement + b.birthCost*b.births ≤ b.available

def residual (b : FoodBudget) : Int :=
  b.available-b.subsistence-b.enforcement-b.birthCost*b.births

theorem feasibleResidualNonnegative (b : FoodBudget) (h : Feasible b) :
    0 ≤ residual b := by
  unfold Feasible at h
  unfold residual
  omega

theorem positiveBirthRequiresSurplus (b : FoodBudget) (h : Feasible b)
    (hb : 0 < b.births) : b.subsistence+b.enforcement < b.available := by
  rcases h with ⟨_, _, hc, _, he⟩
  have hp := Int.mul_pos hc hb
  omega

theorem noBirthAtExhaustedBudget (b : FoodBudget) (h : Feasible b)
    (he : b.available ≤ b.subsistence+b.enforcement) : b.births = 0 := by
  have hn := h.2.2.2.1
  by_cases hp : 0 < b.births
  · have hs := positiveBirthRequiresSurplus b h hp
    omega
  · omega

theorem additionalFoodPreservesFeasibility (b : FoodBudget) (h : Feasible b)
    (extra : Int) (hx : 0 ≤ extra) :
    Feasible { b with available := b.available+extra } := by
  rcases h with ⟨hs, he, hc, hn, hb⟩
  exact ⟨hs, he, hc, hn, by dsimp; omega⟩

-- The ledger distinguishes a within-system transfer from destruction/outflow.
def actorAfterTransfer (stock transfer : Int) : Int := stock-transfer
def recipientAfterTransfer (stock transfer : Int) : Int := stock+transfer

theorem transferConservesFood (a b transfer : Int) :
    actorAfterTransfer a transfer + recipientAfterTransfer b transfer = a+b := by
  unfold actorAfterTransfer recipientAfterTransfer
  omega

theorem consumedFoodLeavesLedger (stock inflow consumption waste : Int) :
    stock+inflow-consumption-waste+consumption+waste = stock+inflow := by omega

-- Two inherited types, with nonnegative integer offspring multiplicities.
-- Parent frequency x/(x+y); offspring frequency x*wA/(x*wA+y*wB).
-- Positive denominators are explicit whenever comparing frequencies.
def selectionGap (x y wA wB : Int) : Int :=
  (x*wA)*(x+y)-x*(x*wA+y*wB)

theorem selectionFrequencyIdentity (x y wA wB : Int) :
    selectionGap x y wA wB = x*y*(wA-wB) := by
  unfold selectionGap
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem selectiveAdvantageRaisesFrequency (x y wA wB : Int)
    (hx : 0 < x) (hy : 0 < y) (hw : wB < wA) :
    0 < selectionGap x y wA wB := by
  rw [selectionFrequencyIdentity]
  exact Int.mul_pos (Int.mul_pos hx hy) (by omega)

theorem equalOffspringRatesNeutral (x y w : Int) : selectionGap x y w w = 0 := by
  rw [selectionFrequencyIdentity]
  simp

theorem positiveFrequencyDenominators (x y wA wB : Int)
    (hx : 0 < x) (hy : 0 < y) (ha : 0 < wA) (hb : 0 ≤ wB) :
    0 < x+y ∧ 0 < x*wA+y*wB := by
  have hp := Int.mul_pos hx ha
  have hn := Int.mul_nonneg (Int.le_of_lt hy) hb
  omega

-- Mutation transfers existing offspring between types, rather than making births.
def mutatedA (selectedA lost gained : Int) := selectedA-lost+gained
def mutatedB (selectedB lost gained : Int) := selectedB+lost-gained

theorem mutationConservesOffspring (a b lost gained : Int) :
    mutatedA a lost gained + mutatedB b lost gained = a+b := by
  unfold mutatedA mutatedB
  omega

theorem validMutationCountsNonnegative (a b lost gained : Int)
    (_ha : 0 ≤ a) (_hb : 0 ≤ b) (hl : 0 ≤ lost) (hg : 0 ≤ gained)
    (hla : lost ≤ a) (hgb : gained ≤ b) :
    0 ≤ mutatedA a lost gained ∧ 0 ≤ mutatedB b lost gained := by
  unfold mutatedA mutatedB
  omega

def selectionMutationGap (x y wA wB lost gained : Int) : Int :=
  mutatedA (x*wA) lost gained * (x+y)-x*(x*wA+y*wB)

theorem selectionMutationIdentity (x y wA wB lost gained : Int) :
    selectionMutationGap x y wA wB lost gained =
    selectionGap x y wA wB + (gained-lost)*(x+y) := by
  unfold selectionMutationGap mutatedA selectionGap
  simp only [Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  omega

theorem excessBackMutationCanReverseSelection :
    0 < selectionGap 10 10 2 1 ∧
    selectionMutationGap 10 10 2 1 10 0 < 0 ∧
    mutatedA 20 10 0 = 10 ∧ mutatedB 10 10 0 = 20 := by decide

-- A two-group exact finite-count version of a multilevel selection decomposition.
-- n_i: parent count; a_i: focal-type parent count; N_i/A_i: offspring counts.
-- Each group's within-frequency gap is A_i*n_i-a_i*N_i.
def pooledGap (a1 a2 n1 n2 A1 A2 N1 N2 : Int) : Int :=
  (A1+A2)*(n1+n2)-(a1+a2)*(N1+N2)

theorem twoGroupSelectionDecomposition (a1 a2 n1 n2 A1 A2 N1 N2 : Int) :
    pooledGap a1 a2 n1 n2 A1 A2 N1 N2 =
      (A1*n1-a1*N1)+(A2*n2-a2*N2)+
      (A1*n2-a2*N1)+(A2*n1-a1*N2) := by
  unfold pooledGap
  simp only [Int.mul_add, Int.add_mul]
  omega

-- Both within-group frequencies fall, but expansion of the high-A group raises
-- the population frequency from 10/20 to 80/101. Group composition matters.
theorem withinGroupDeclineCanAccompanyGlobalIncrease :
    (80 : Int)*10 < 9*100 ∧ (0 : Int)*10 < 1*1 ∧
    (9 : Int) ≤ 10 ∧ (1 : Int) ≤ 10 ∧ (80 : Int) ≤ 100 ∧
    0 < pooledGap 9 1 10 10 80 0 100 1 := by decide

-- Welfare and mutant invasion are different objects, even in a donation game.
def donation (cooperateSelf cooperateOther : Bool) : Int :=
  (if cooperateOther then 3 else 0)-(if cooperateSelf then 1 else 0)

theorem higherGroupWelfareDoesNotPreventIndividualDefection :
    donation true true + donation true true >
      donation false true + donation true false ∧
    donation false true > donation true true := by decide

structure Outcome where
  ownerIncome : Int
  survivingOffspring : Int
  residentConsumption : Int

def outcomeA : Outcome := ⟨9,4,8⟩
def outcomeB : Outcome := ⟨3,8,12⟩

theorem institutionalFitnessObjectivesCanDisagree :
    outcomeA.ownerIncome > outcomeB.ownerIncome ∧
    outcomeA.survivingOffspring < outcomeB.survivingOffspring ∧
    outcomeA.residentConsumption < outcomeB.residentConsumption := by decide

-- Merely scaling all payoffs with an abundance index cannot change the sign.
theorem commonPositiveScalingPreservesInvasion (resident mutant factor : Int)
    (hf : 0 < factor) :
    factor*resident < factor*mutant ↔ resident < mutant := by
  constructor
  · intro h
    by_cases hn : resident < mutant
    · exact hn
    · have hm := Int.mul_le_mul_of_nonneg_left (show mutant ≤ resident by omega)
        (Int.le_of_lt hf)
      omega
  · intro h
    have hp := Int.mul_pos hf (show 0 < mutant-resident by omega)
    rw [Int.mul_sub] at hp
    omega

-- Resource limitation must alter mechanisms/constraints or relative payoffs;
-- the theorem above is not a claim that real scarcity leaves incentives unchanged.
end ResourceSelection
