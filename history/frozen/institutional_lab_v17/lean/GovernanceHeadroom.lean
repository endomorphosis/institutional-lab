import Std
/-! Conditional exact arithmetic only, not Python refinement, demographic
persistence, empirical calibration, or a political/ESS theorem. -/
namespace GovernanceHeadroom

def netHarvest (h q : Int) : Int := 3*h+q
def baselineDemand (n b : Int) : Int := 2*n+4*b+2

/-- Partition assumes actual disjoint eligible workers, not just counts. -/
theorem workerPartition (h c i g idle : Nat) (p : h+c+i+g+idle=20) :
    h+c+i+g≤20 := by omega

theorem grossNetEffort (h q : Int) : (4*h+q)-h=netHarvest h q := by
  unfold netHarvest; omega

/-- Assumes 20 capable adults, two industry shifts, one paid birth,24 people. -/
theorem marginIdentity (h c g q : Int) (p : h+c+2+g=20) :
    netHarvest h q-baselineDemand 24 1=q-3*c-3*g := by
  unfold netHarvest baselineDemand; omega

theorem existingDeficit : netHarvest 13 12-baselineDemand 24 1 = -3 := by decide

theorem existingCannotCover : ¬ baselineDemand 24 1≤netHarvest 13 12 := by decide

theorem prospectiveMargin : netHarvest 13 20-baselineDemand 24 1=5 := by decide

theorem prospectiveAfterGovFood : netHarvest 13 20-baselineDemand 24 1-2=3 := by decide

/-- A dividend competes with treasury reserve; it is not a new output. -/
theorem residualConstraint (d r : Int) :
    baselineDemand 24 1+2+d+r≤netHarvest 13 20 ↔ d+r≤3 := by
  unfold baselineDemand netHarvest; omega

theorem transferNotProduction (bank personal dividend : Int) :
    (bank-dividend)+(personal+dividend)=bank+personal := by omega

theorem serviceAllocation : (7+6=13) ∧ (7*2+6=20) ∧ (20≤2*13) ∧
    (4*5=20) ∧ (7*6+6*5=72) ∧ (72-13=59) := by decide

/-- Tenths of energy: recycle/build20 plus operation20 consumes all40. -/
theorem exactEnergyBudget : (10+10+20=40) ∧ (40-40=0) := by decide

def growth (b : Nat) : Nat := min 120 (min (500-b) (b/5))
def biomassStep (b : Nat) : Nat := b+growth b-72

theorem biomassBand (b : Nat) (lo : 400≤b) (hi : b≤428) :
    408≤biomassStep b ∧ biomassStep b≤428 := by
  unfold biomassStep growth
  simp only [Nat.min_def]
  split <;> split <;> omega

theorem biomassReserveFeasible (b : Nat) (lo : 400≤b) (hi : b≤428) :
    72+400≤b+growth b := by
  have h := biomassBand b lo hi
  unfold biomassStep at h
  omega

theorem biomassFixedPoint : biomassStep 428=428 := by decide

/-- Only this deterministic biomass update is iterated, not an ABM. -/
theorem biomassBandAllSteps (b : Nat) (lo : 400≤b) (hi : b≤428) :
    ∀ n : Nat, 400≤Nat.repeat biomassStep n b ∧ Nat.repeat biomassStep n b≤428 := by
  intro n
  induction n with
  | zero => exact ⟨lo,hi⟩
  | succ n ih =>
    have h := biomassBand (Nat.repeat biomassStep n b) ih.1 ih.2
    simpa only [Nat.repeat] using (show 400≤biomassStep (Nat.repeat biomassStep n b) ∧
      biomassStep (Nat.repeat biomassStep n b)≤428 from ⟨by omega,h.2⟩)

/-- Assumes funded perfect-recovery unit flows with snapshot buffers. -/
theorem finiteReplacementPools : (1-1+1=1) ∧ (4-1+1=4) ∧
    (1-1+1=1) ∧ (1+4+1=6) := by decide

def expiryStep (offsets : List Nat) : List Nat :=
  ((offsets.filter (fun k => k>1)).map (fun k => k-1))++[4]

theorem finiteReplacementOffsets : expiryStep [1,2,3,4]=[1,2,3,4] := by decide

/-- One funded replacement each period is assumed, not free infinite life. -/
theorem finiteReplacementAllSteps : ∀ n : Nat,
    Nat.repeat expiryStep n [1,2,3,4]=[1,2,3,4] := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih => simp only [Nat.repeat,ih,finiteReplacementOffsets]

end GovernanceHeadroom
