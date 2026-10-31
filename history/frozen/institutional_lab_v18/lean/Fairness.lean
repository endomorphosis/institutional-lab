import Std

/-!
Exact rational-grid donation game, not a theorem about human populations.
A parameter x encodes x / scale. A is a common numerator over scale^3;
B (the explicit reduced-form assortment game) is over scale^4. No division,
rounding, floating point, or truncation occurs. Valid requires positive scale.
The rational-mixture ESS definition quantifies over ALL natural-number weights,
not just pure mutants or a finite grid. Real-weight extension is not claimed.
No implementation refinement or historical calibration is claimed.
-/
namespace Fairness
inductive Strategy where | E | F | D deriving DecidableEq, Repr
open Strategy

structure Parameters where
  scale : Int
  benefit : Int
  cost : Int
  sameTag : Int
  leakage : Int
  monitoring : Int
  assortment : Int
  deriving Repr

def Valid (p : Parameters) : Prop :=
  0 < p.scale ∧ 0 < p.cost ∧ p.cost < p.benefit ∧
  0 ≤ p.sameTag ∧ p.sameTag ≤ p.scale ∧
  0 ≤ p.leakage ∧ p.leakage ≤ p.scale ∧ 0 ≤ p.monitoring ∧
  0 ≤ p.assortment ∧ p.assortment ≤ p.scale

def A (p : Parameters) : Strategy → Strategy → Int
  | E, E => p.sameTag * (p.benefit-p.cost) * p.scale
  | E, F => p.sameTag * (p.benefit-p.cost) * p.scale +
      (p.scale-p.sameTag)*p.leakage*p.benefit
  | E, D => -p.sameTag*p.cost*p.scale
  | F, E => p.sameTag * (p.benefit-p.cost) * p.scale -
      (p.scale-p.sameTag)*p.leakage*p.cost-p.monitoring*p.scale*p.scale
  | F, F => (p.benefit-p.cost)*p.scale*p.scale-p.monitoring*p.scale*p.scale
  | F, D => -p.leakage*p.cost*p.scale-p.monitoring*p.scale*p.scale
  | D, E => p.sameTag*p.benefit*p.scale
  | D, F => p.leakage*p.benefit*p.scale
  | D, D => 0

-- Reduced-form matching assumption, not singleton assortment derived from a lattice.
def B (p : Parameters) (i j : Strategy) : Int :=
  p.assortment * A p i i + (p.scale-p.assortment) * A p i j

def invasionGain (p : Parameters) : Int :=
  (p.scale-p.sameTag) *
    (p.assortment*(p.benefit-p.cost)*p.scale -
     (p.scale-p.assortment)*p.leakage*p.cost) -
  p.monitoring*p.scale*p.scale*p.scale

theorem exactAssortmentGain (p : Parameters) :
    B p F E - B p E E = invasionGain p := by
  unfold B A invasionGain
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem invasionThreshold (p : Parameters) :
    B p E E < B p F E ↔
    p.monitoring*p.scale*p.scale*p.scale <
      (p.scale-p.sameTag) *
       (p.assortment*(p.benefit-p.cost)*p.scale -
        (p.scale-p.assortment)*p.leakage*p.cost) := by
  have h := exactAssortmentGain p
  unfold invasionGain at h
  omega

theorem randomMatchingGap (p : Parameters) :
    A p F E - A p E E =
      -(p.scale-p.sameTag)*p.leakage*p.cost-p.monitoring*p.scale*p.scale := by
  simp only [A, Int.neg_mul]
  omega

theorem noRandomMatchingInvasion (p : Parameters) (h : Valid p) :
    A p F E ≤ A p E E := by
  rcases h with ⟨hq, hc, _, _, hs, hl, _, hk, _, _⟩
  have hsc : 0 ≤ p.scale-p.sameTag := by omega
  have hx := Int.mul_nonneg (Int.mul_nonneg hsc hl) (Int.le_of_lt hc)
  have hy := Int.mul_nonneg (Int.mul_nonneg hk (Int.le_of_lt hq)) (Int.le_of_lt hq)
  simp only [A]
  omega

theorem costlyRandomMatchingDisadvantage (p : Parameters) (h : Valid p)
    (hk : 0 < p.monitoring) : A p F E < A p E E := by
  rcases h with ⟨hq, hc, _, _, hs, hl, _, _, _, _⟩
  have hsc : 0 ≤ p.scale-p.sameTag := by omega
  have hx := Int.mul_nonneg (Int.mul_nonneg hsc hl) (Int.le_of_lt hc)
  have hy := Int.mul_pos (Int.mul_pos hk hq) hq
  simp only [A]
  omega

theorem scaleDenominatorsPositive (p : Parameters) (h : Valid p) :
    0 < p.scale*p.scale*p.scale ∧ 0 < p.scale*p.scale*p.scale*p.scale := by
  have hq := h.1
  have h3 := Int.mul_pos (Int.mul_pos hq hq) hq
  exact ⟨h3, Int.mul_pos h3 hq⟩

theorem residentFairnessBeatsEthnocentricIff (p : Parameters) :
    A p E F < A p F F ↔
    p.monitoring*p.scale*p.scale <
      (p.scale-p.sameTag)*((p.benefit-p.cost)*p.scale-p.leakage*p.benefit) := by
  simp only [A, Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem residentFairnessBeatsDefectorIff (p : Parameters) :
    A p D F < A p F F ↔
    p.monitoring*p.scale*p.scale <
      p.scale*((p.benefit-p.cost)*p.scale-p.leakage*p.benefit) := by
  simp only [A, Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

-- Enlarging the strategy set matters. H helps all and pays no monitoring cost.
-- Against an all-F population both cooperate, but H avoids the overhead.
def unconditionalAgainstFair (p : Parameters) : Int :=
  (p.benefit-p.cost)*p.scale*p.scale

theorem unconditionalCooperatorInvadesWhenMonitoringCostly
    (p : Parameters) (h : Valid p) (hk : 0 < p.monitoring) :
    A p F F < unconditionalAgainstFair p := by
  have hq := h.1
  have hcost := Int.mul_pos (Int.mul_pos hk hq) hq
  simp only [A, unconditionalAgainstFair]
  omega

-- This well-mixed countermodel does NOT reproduce the papers' spatial ecology.
theorem defectorInvadesTagCooperators (p : Parameters) (h : Valid p)
    (hs : 0 < p.sameTag) : A p E E < A p D E := by
  rcases h with ⟨hq, hc, _, _, _, _, _, _, _, _⟩
  have hg := Int.mul_pos (Int.mul_pos hs hc) hq
  simp only [A, Int.mul_sub, Int.sub_mul]
  omega

-- Exact contrast for two same-tag rates, holding other parameters fixed.
def diversityCoefficient (p : Parameters) : Int :=
  p.assortment*(p.benefit-p.cost)*p.scale -
  (p.scale-p.assortment)*p.leakage*p.cost

theorem diversityDifference (p : Parameters) (s₁ s₂ : Int) :
    invasionGain {p with sameTag := s₁} - invasionGain {p with sameTag := s₂} =
    (s₂-s₁)*diversityCoefficient p := by
  unfold invasionGain diversityCoefficient
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul]
  simp only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem diversityHelpsWhenCoefficientPositive (p : Parameters) (s₁ s₂ : Int)
    (hs : s₁ < s₂) (hg : 0 < diversityCoefficient p) :
    invasionGain {p with sameTag := s₂} < invasionGain {p with sameTag := s₁} := by
  have hd := diversityDifference p s₁ s₂
  have hm := Int.mul_pos (show 0 < s₂-s₁ by omega) hg
  omega

theorem diversityHurtsWhenCoefficientNegative (p : Parameters) (s₁ s₂ : Int)
    (hs : s₁ < s₂) (hg : diversityCoefficient p < 0) :
    invasionGain {p with sameTag := s₁} < invasionGain {p with sameTag := s₂} := by
  have hd := diversityDifference p s₁ s₂
  have hm := Int.mul_neg_of_pos_of_neg (show 0 < s₂-s₁ by omega) hg
  omega

-- Arbitrary rational mixture encoded as nonnegative counts / their total.
def againstMixture (pay : Strategy → Strategy → Int) (i : Strategy)
    (e f d : Nat) : Int :=
  (e : Int)*pay i E + (f : Int)*pay i F + (d : Int)*pay i D

def mutantAgainstResident (pay : Strategy → Strategy → Int) (e f d : Nat) : Int :=
  (e : Int)*pay E F + (f : Int)*pay F F + (d : Int)*pay D F

-- Standard first-order/tie-break ESS criterion, restricted to rational mutants.
def RationalESS (pay : Strategy → Strategy → Int) : Prop :=
  ∀ e f d : Nat, 0 < e+d →
    mutantAgainstResident pay e f d < ((e+f+d : Nat) : Int)*pay F F ∨
    (mutantAgainstResident pay e f d = ((e+f+d : Nat) : Int)*pay F F ∧
      (e : Int)*againstMixture pay E e f d +
      (f : Int)*againstMixture pay F e f d +
      (d : Int)*againstMixture pay D e f d <
      ((e+f+d : Nat) : Int)*againstMixture pay F e f d)

theorem strictAdvantagesProtectAllRationalMixtures
    (pay : Strategy → Strategy → Int)
    (he : pay E F < pay F F) (hd : pay D F < pay F F)
    (e f d : Nat) (hmut : 0 < e+d) :
    mutantAgainstResident pay e f d < ((e+f+d : Nat) : Int)*pay F F := by
  have he0 : 0 ≤ (e : Int) := by omega
  have hd0 : 0 ≤ (d : Int) := by omega
  have hEg : 0 < pay F F-pay E F := by omega
  have hDg : 0 < pay F F-pay D F := by omega
  have hEn := Int.mul_nonneg he0 (Int.le_of_lt hEg)
  have hDn := Int.mul_nonneg hd0 (Int.le_of_lt hDg)
  have hsum : 0 < (e : Int)*(pay F F-pay E F) + (d : Int)*(pay F F-pay D F) := by
    by_cases hepos : 0 < e
    · have hp := Int.mul_pos (show 0 < (e : Int) by omega) hEg
      omega
    · have hp := Int.mul_pos (show 0 < (d : Int) by omega) hDg
      omega
  unfold mutantAgainstResident
  simp only [Int.natCast_add, Int.add_mul]
  simp only [Int.mul_sub] at hsum
  omega

theorem strictAdvantagesImplyRationalESS (pay : Strategy → Strategy → Int)
    (he : pay E F < pay F F) (hd : pay D F < pay F F) : RationalESS pay := by
  intro e f d hmut
  exact Or.inl (strictAdvantagesProtectAllRationalMixtures pay he hd e f d hmut)

-- b=3,c=1,s=.5,l=.1,k=.1, all encoded at scale 10.
def randomExample : Parameters := ⟨10,30,10,5,1,1,0⟩
def assortedExample : Parameters := { randomExample with assortment := 2 }

theorem examplesValid : Valid randomExample ∧ Valid assortedExample := by
  unfold Valid randomExample assortedExample
  decide

theorem randomExamplePayoffs :
    A randomExample F E = 850 ∧ A randomExample E E = 1000 ∧
    A randomExample F F = 1900 ∧ A randomExample E F = 1150 ∧
    A randomExample D F = 300 := by decide

theorem fairnessFailsToInvadeRandomExample :
    A randomExample F E < A randomExample E E := by decide

theorem establishedFairnessStableWithoutEmergence : RationalESS (A randomExample) :=
  strictAdvantagesImplyRationalESS _ (by decide) (by decide)

theorem assortedExamplePayoffs :
    B assortedExample F E = 10600 ∧ B assortedExample E E = 10000 ∧
    B assortedExample F F = 19000 ∧ B assortedExample E F = 11200 ∧
    B assortedExample D F = 2400 := by decide

theorem fairnessInvadesAssortedExample :
    B assortedExample E E < B assortedExample F E := by decide

theorem assortedFairnessRationalESS : RationalESS (B assortedExample) :=
  strictAdvantagesImplyRationalESS _ (by decide) (by decide)

-- Accountability is a separate incentive model. Expected sanction already uses
-- comparable present-value units; no fiscal transfer is called a social loss.
def honoredUtility (base : Int) := base
def divertedUtility (base gain expectedLoss : Int) := base+gain-expectedLoss

theorem profitableDiversionThreshold (base gain expectedLoss : Int) :
    honoredUtility base < divertedUtility base gain expectedLoss ↔ expectedLoss < gain := by
  unfold honoredUtility divertedUtility
  omega

theorem sufficientAccountability (base gain expectedLoss : Int) (h : gain ≤ expectedLoss) :
    divertedUtility base gain expectedLoss ≤ honoredUtility base := by
  unfold honoredUtility divertedUtility
  omega
end Fairness
