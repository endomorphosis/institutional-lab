import Std

/-! Conditional finite-population exit discipline, not an empirical institutional verdict.
Each row represents one distinct resident who stays under restraint. `allocatedSlot`
means a jointly feasible destination allocation, not repeated counting of one slot.
Utilities and owner losses use separate exact common-denominator units. Net lost
owner contribution is already discounted, exposure-adjusted, and net of replacement,
cost savings and other offsets; nonnegativity is a substantive restriction.
A policy comparison additionally assumes all and only eligible residents exit,
no other payoff changes except `gain`, and a fixed feasible allocation. These are
model assumptions, not consequences of liquidity data or proofs about the engine.
-/
namespace ExitDiscipline

structure Resident where
  originAfter : Int
  destination : Int
  movingCost : Nat
  liquidResources : Nat
  admitted : Bool
  allocatedSlot : Bool
  departureAllowed : Bool
  lostContribution : Nat
  deriving DecidableEq, Repr

def feasible (r : Resident) : Bool :=
  r.admitted && r.allocatedSlot && r.departureAllowed &&
  decide (r.movingCost ≤ r.liquidResources) &&
  decide (r.originAfter < r.destination - (r.movingCost : Int))

def count (eligible : Resident → Bool) : List Resident → Nat
  | [] => 0
  | r :: rs => (if eligible r then 1 else 0) + count eligible rs

def loss (eligible : Resident → Bool) : List Resident → Nat
  | [] => 0
  | r :: rs => (if eligible r then r.lostContribution else 0) + loss eligible rs

/-- Per-resident lower bounds convert eligible mass to lost owner value. -/
theorem massLossLowerBound (eligible : Resident → Bool) (rs : List Resident)
    (minimum : Nat)
    (bounded : ∀ r ∈ rs, eligible r = true → minimum ≤ r.lostContribution) :
    count eligible rs * minimum ≤ loss eligible rs := by
  induction rs with
  | nil => simp [count, loss]
  | cons r rs ih =>
    have ht := ih (by intro x hx he; exact bounded x (by simp [hx]) he)
    by_cases he : eligible r = true
    · have hr := bounded r (by simp) he
      simp [count, loss, he, Nat.add_mul] at *
      omega
    · simp [count, loss, he] at *; exact ht

/-- Per-resident upper bounds also bound aggregate owner loss. -/
theorem massLossUpperBound (eligible : Resident → Bool) (rs : List Resident)
    (maximum : Nat)
    (bounded : ∀ r ∈ rs, eligible r = true → r.lostContribution ≤ maximum) :
    loss eligible rs ≤ count eligible rs * maximum := by
  induction rs with
  | nil => simp [count, loss]
  | cons r rs ih =>
    have ht := ih (by intro x hx he; exact bounded x (by simp [hx]) he)
    by_cases he : eligible r = true
    · have hr := bounded r (by simp) he
      simp [count, loss, he, Nat.add_mul] at *
      omega
    · simp [count, loss, he] at *; exact ht

/-- A restricted feasible set cannot increase lost nonnegative contribution. -/
theorem restrictedSetLoss (small large : Resident → Bool) (rs : List Resident)
    (subset : ∀ r ∈ rs, small r = true → large r = true) :
    loss small rs ≤ loss large rs := by
  induction rs with
  | nil => simp [loss]
  | cons r rs ih =>
    have ht := ih (by intro x hx he; exact subset x (by simp [hx]) he)
    have hr := subset r (by simp)
    cases hs : small r <;> cases hl : large r <;> simp [loss, hs, hl] at * <;> omega

/-- Raising only the moving cost cannot create a feasible exit. -/
theorem increasedCostRestricts (r : Resident) (newCost : Nat)
    (raised : r.movingCost ≤ newCost)
    (exits : feasible {r with movingCost := newCost} = true) : feasible r = true := by
  simp [feasible] at *
  rcases exits with ⟨⟨⟨⟨ha, hs⟩, hd⟩, hw⟩, hu⟩
  exact ⟨⟨⟨⟨ha, hs⟩, hd⟩, by omega⟩, by omega⟩

/-- A common cost increase lowers owner exit loss under fixed resident attributes. -/
theorem raisedCostsWeaklyReduceLoss (rs : List Resident) (newCost : Resident → Nat)
    (raised : ∀ r ∈ rs, r.movingCost ≤ newCost r) :
    loss (fun r => feasible {r with movingCost := newCost r}) rs ≤ loss feasible rs := by
  apply restrictedSetLoss
  intro r hr he
  exact increasedCostRestricts r (newCost r) (raised r hr) he

/-- The all-else-equal owner payoff law is explicit, not an empirical premise hidden
inside a claim that legal exit or observed moving rates imply owner discipline. -/
def extractReturn (baseline : Int) (gain : Nat) (rs : List Resident) : Int :=
  baseline + (gain : Int) - (loss feasible rs : Int)

theorem restraintOptimalIffLossCoversGain (baseline : Int) (gain : Nat)
    (rs : List Resident) :
    extractReturn baseline gain rs ≤ baseline ↔ gain ≤ loss feasible rs := by
  unfold extractReturn; omega

theorem feasibleMassSufficient (baseline : Int) (gain minimum : Nat)
    (rs : List Resident)
    (bounded : ∀ r ∈ rs, feasible r = true → minimum ≤ r.lostContribution)
    (covers : gain ≤ count feasible rs * minimum) :
    extractReturn baseline gain rs ≤ baseline := by
  have h := massLossLowerBound feasible rs minimum bounded
  exact (restraintOptimalIffLossCoversGain baseline gain rs).mpr (by omega)

/-- A scenario lower bound on *jointly feasible incremental exits* suffices.
Savings-capacity marginals alone do not establish `massBound`: population/estimand
transfer, allocation, admission, permission, utility and response remain separate. -/
theorem scenarioMassBoundSufficient (baseline : Int) (gain minimum lowerMass : Nat)
    (rs : List Resident)
    (massBound : lowerMass ≤ count feasible rs)
    (bounded : ∀ r ∈ rs, feasible r = true → minimum ≤ r.lostContribution)
    (covers : gain ≤ lowerMass * minimum) :
    extractReturn baseline gain rs ≤ baseline := by
  apply feasibleMassSufficient baseline gain minimum rs bounded
  have h := Nat.mul_le_mul_right minimum massBound
  omega

theorem scenarioLowerBoundStrictRestraint (baseline : Int)
    (gain minimum lowerMass : Nat) (rs : List Resident)
    (massBound : lowerMass ≤ count feasible rs)
    (bounded : ∀ r ∈ rs, feasible r = true → minimum ≤ r.lostContribution)
    (strict : gain < lowerMass * minimum) :
    extractReturn baseline gain rs < baseline := by
  have h := massLossLowerBound feasible rs minimum bounded
  have hm := Nat.mul_le_mul_right minimum massBound
  unfold extractReturn; omega

theorem scenarioUpperBoundStrictExtraction (baseline : Int)
    (gain maximum upperMass : Nat) (rs : List Resident)
    (massBound : count feasible rs ≤ upperMass)
    (bounded : ∀ r ∈ rs, feasible r = true → r.lostContribution ≤ maximum)
    (strict : upperMass * maximum < gain) :
    baseline < extractReturn baseline gain rs := by
  have h := massLossUpperBound feasible rs maximum bounded
  have hm := Nat.mul_le_mul_right maximum massBound
  unfold extractReturn; omega

/-- A separate response/payoff bridge is REQUIRED when comparing an external model.
This theorem does not establish those equations for any simulator or society. -/
theorem externalPayoffBridge (restraint extraction baseline : Int) (gain : Nat)
    (rs : List Resident)
    (restraintLaw : restraint = baseline)
    (extractionLaw : extraction = extractReturn baseline gain rs) :
    extraction ≤ restraint ↔ gain ≤ loss feasible rs := by
  rw [restraintLaw, extractionLaw]
  exact restraintOptimalIffLossCoversGain baseline gain rs

def mobile : Resident := ⟨2, 8, 2, 3, true, true, true, 4⟩
def illiquid : Resident := {mobile with liquidResources := 1}
def lowExposure : Resident := {mobile with lostContribution := 1}

theorem worksWithSufficientExposure :
    count feasible [mobile, mobile] = 2 ∧
    loss feasible [mobile, mobile] = 8 ∧
    extractReturn 100 7 [mobile, mobile] < 100 := by decide

theorem permissionWithoutLiquidityFails :
    illiquid.departureAllowed = true ∧ count feasible [illiquid] = 0 ∧
    (100 : Int) < extractReturn 100 1 [illiquid] := by decide

theorem actualExitWithInsufficientExposureFails :
    count feasible [lowExposure] = 1 ∧
    (100 : Int) < extractReturn 100 2 [lowExposure] := by decide

theorem equalityIsNotStrictDiscipline :
    extractReturn 100 4 [mobile] = 100 := by decide

theorem unavailableSlotBlocksExit :
    feasible {mobile with allocatedSlot := false} = false := by decide

end ExitDiscipline
