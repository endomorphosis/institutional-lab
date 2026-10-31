import Std

/-! Exact ledger composition contracts in common integer units (or cleared
rational denominators). These conditional statements do not verify Python or
floating-point execution, economic ESS, stochastic viability, or human validity.
Feasibility, unique actor IDs and accurate phase measurements remain premises. -/
namespace IntegratedLedger

/-- Transfer debits and credits the same physical amount. -/
theorem transferConserves (source destination amount : Int) :
    (source - amount) + (destination + amount) = source + destination := by omega

/-- Consumption reduces stock exactly once. -/
theorem consumeOnce (source other consumed : Int) :
    (source - consumed) + other = source + other - consumed := by omega

/-- Natural subtraction is exact only for a feasible debit. -/
theorem feasibleTransfer (source destination amount : Nat) (funded : amount ≤ source) :
    (source - amount) + (destination + amount) = source + destination := by omega

/-- Explicit private/public harvest taxes are internal transfers, not extra
harvest or an ecological loss. Net harvest receipts enter private stores. -/
theorem harvestTaxConserves
    (biomass privateStore treasury privateGross publicGross privateTax publicTax : Int) :
    (biomass - privateGross - publicGross) +
      (privateStore + privateGross - privateTax + publicGross - publicTax) +
      (treasury + privateTax + publicTax) = biomass + privateStore + treasury := by omega

theorem taxBound (gross tax : Int) (nonnegative : 0 ≤ tax) (bounded : tax ≤ gross) :
    0 ≤ tax ∧ 0 ≤ gross - tax ∧ tax + (gross - tax) = gross := by omega

/-- Distributable actual cash, not profit. An unfunded reserve allows zero. -/
def availableCash (cash reserve : Int) : Int := max 0 (cash - reserve)

theorem payoutNonnegativeBalance (cash reserve payout : Int)
    (cashNonnegative : 0 ≤ cash) (reserveNonnegative : 0 ≤ reserve)
    (bounded : payout ≤ availableCash cash reserve) : 0 ≤ cash - payout := by
  unfold availableCash at bounded
  omega

theorem fundedReserveRetained (cash reserve payout : Int)
    (funded : reserve ≤ cash) (bounded : payout ≤ availableCash cash reserve) :
    reserve ≤ cash - payout := by
  unfold availableCash at bounded
  omega

theorem underfundedNoPayout (cash reserve payout : Int)
    (underfunded : cash ≤ reserve) (nonnegative : 0 ≤ payout)
    (bounded : payout ≤ availableCash cash reserve) : payout = 0 := by
  unfold availableCash at bounded
  omega

/-- Claims are liabilities, not a third physical stock; funding moves cash. -/
theorem escrowAllocation (free escrow claim : Nat) (funded : claim ≤ free) :
    (free - claim) + (escrow + claim) = free + escrow := by omega

/-- Release transfers escrow to a recipient without debiting free cash again. -/
theorem escrowRelease (free escrow recipient release : Nat) (funded : release ≤ escrow) :
    free + (escrow - release) + (recipient + release) = free + escrow + recipient := by omega

theorem escrowRoundTrip (free escrow recipient claim : Int) :
    (free - claim) + ((escrow + claim) - claim) + (recipient + claim) =
      free + escrow + recipient := by omega

/-- Two measured phases telescope. -/
theorem composePhases (before middle after growth1 growth2 outflow1 outflow2 : Int)
    (first : middle = before + growth1 - outflow1)
    (second : after = middle + growth2 - outflow2) :
    after = before + (growth1 + growth2) - (outflow1 + outflow2) := by omega

/-- Any finite phase prefix telescopes if every phase reports its stock change
correctly. Internal transfers cancel; genuine growth/outflows appear once. -/
theorem phasePrefix (stock growth outflow totalGrowth totalOutflow : Nat → Int)
    (growthZero : totalGrowth 0 = 0) (outflowZero : totalOutflow 0 = 0)
    (growthStep : ∀ n, totalGrowth (n+1) = totalGrowth n + growth n)
    (outflowStep : ∀ n, totalOutflow (n+1) = totalOutflow n + outflow n)
    (phaseStep : ∀ n, stock (n+1) = stock n + growth n - outflow n) :
    ∀ n, stock n = stock 0 + totalGrowth n - totalOutflow n := by
  intro n
  induction n with
  | zero => omega
  | succ n ih => rw [phaseStep, growthStep, outflowStep]; omega

/-- A pending removal is bound to actor ID, not office. IDs must not be reused
while a pending action exists. -/
def applyRemoval (current : Option Nat) (target : Nat) : Option Nat :=
  if current = some target then none else current

theorem targetedRemoval (target : Nat) : applyRemoval (some target) target = none := by
  simp [applyRemoval]

theorem successorProtected (target successor : Nat) (distinct : successor ≠ target) :
    applyRemoval (some successor) target = some successor := by
  simp [applyRemoval, distinct]

theorem vacantOfficeUnchanged (target : Nat) : applyRemoval none target = none := by
  simp [applyRemoval]

theorem removalIdempotent (current : Option Nat) (target : Nat) :
    applyRemoval (applyRemoval current target) target = applyRemoval current target := by
  unfold applyRemoval
  split <;> simp_all

/-- Feasible deaths are bounded by the population including newborns. -/
theorem populationBookkeeping (population births deaths : Nat)
    (feasible : deaths ≤ population + births) :
    (population + births - deaths) + deaths = population + births := by omega

/-- Realized biallelic birth/death counts preserve the specified copies per
individual. The runtime abstraction uses one binary copy per person per locus;
two copies is a separate mathematical illustration, not the runtime model.
This says nothing about inheritance probabilities or selection. -/
theorem alleleCopyBookkeeping (copiesPerIndividual : Int)
    (population births deaths nextPopulation a b bornA bornB diedA diedB nextA nextB : Int)
    (initial : a + b = copiesPerIndividual * population)
    (birthLedger : bornA + bornB = copiesPerIndividual * births)
    (deathLedger : diedA + diedB = copiesPerIndividual * deaths)
    (populationLedger : nextPopulation = population + births - deaths)
    (aLedger : nextA = a + bornA - diedA)
    (bLedger : nextB = b + bornB - diedB) :
    nextA + nextB = copiesPerIndividual * nextPopulation := by
  rw [populationLedger, Int.mul_sub, Int.mul_add]
  omega

/-- Mutation changes a copy's class, not the total number of copies. -/
theorem mutationConservesCopies (a b forward backward : Int) :
    (a - forward + backward) + (b + forward - backward) = a + b := by omega

end IntegratedLedger
