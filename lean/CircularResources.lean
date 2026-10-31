import Std

/-! Exact ledger algebra, after clearing rational denominators. These conditional
statements do not verify Python execution or establish stochastic persistence.
Delivered renewable electricity is the boundary; no astronomical premise. -/
namespace CircularResources

/-- A reservation and its explicitly routed products conserve tracked material. -/
theorem transferConserves (source product dispersed inaccessible amount good d u : Int)
    (routes : good + d + u = amount) :
    (source - amount) + (product + good) + (dispersed + d) +
      (inaccessible + u) = source + product + dispersed + inaccessible := by omega

/-- Denominator-cleared yield: residues are routed, not discarded. -/
theorem yieldResidue (quantity numerator denominator : Int) :
    quantity * numerator + quantity * (denominator - numerator) =
      quantity * denominator := by
  simp only [Int.mul_sub]; omega

/-- Dispatch closes storage plus constant delivered input into use and spill. -/
theorem storageDispatch (storage delivered used spill next : Int)
    (balance : next = storage + delivered - used - spill) :
    storage + delivered = used + spill + next := by omega

/-- Heat is the destination of used electricity, not a material debit. -/
theorem heatDoesNotRequireMaterialLoss :
    ∃ (massBefore massAfter delivered used heat : Nat),
      0 < massBefore ∧ massAfter = massBefore ∧ 0 < heat ∧
      delivered = used ∧ used = heat := by
  exact ⟨1, 1, 3, 3, 3, by decide⟩

/-- At unit yield, equal build/retirement/recycling flows leave all three
material pools stationary. Feasibility separately requires snapshot inputs,
energy, labor, food and capacity; equality alone does not grant those inputs. -/
theorem losslessStationaryPools (refined equipment scrap flow : Int) :
    refined - flow + flow = refined ∧
    equipment - flow + flow = equipment ∧
    scrap - flow + flow = scrap := by omega

/-- Repeating any stationary transition preserves its state at every horizon. -/
theorem stationaryForever {State : Type} (step : State → State) (s : State)
    (fixed : step s = s) : ∀ n : Nat, Nat.repeat step n s = s := by
  intro n
  induction n with
  | zero => rfl
  | succ n ih => simp [Nat.repeat, ih, fixed]

/-- Fixed positive inaccessible loss per completed material-service period
accumulates. This is conditional on that loss law, not universal depletion. -/
theorem cumulativeLeak (lost : Nat → Nat) (leak : Nat)
    (initial : lost 0 = 0)
    (step : ∀ n, lost (n+1) = lost n + leak) :
    ∀ n, lost n = n * leak := by
  intro n
  induction n with
  | zero => simpa using initial
  | succ n ih => rw [step, ih, Nat.add_mul]; simp

/-- A finite initial stock cannot support a service floor after cumulative
irreversible leakage exceeds its spare inventory. No demographic conclusion. -/
theorem finiteStockServiceBound (initial remaining lost service n leak : Nat)
    (conserved : remaining + lost = initial)
    (accumulated : lost = n * leak)
    (serviceFloor : service ≤ remaining) :
    service + n * leak ≤ initial := by omega

theorem excessiveLeakBlocksService (initial remaining lost service n leak : Nat)
    (conserved : remaining + lost = initial)
    (accumulated : lost = n * leak)
    (excess : initial < service + n * leak) : ¬ service ≤ remaining := by omega

/-- A strictly positive fixed leak bounds the count of completed periods by
initial stock (in the chosen common integer mass scale), even before imposing
any positive service floor. This is not a bound when leak is zero. -/
theorem positiveLeakFinitePeriods (initial remaining lost n leak : Nat)
    (conserved : remaining + lost = initial)
    (accumulated : lost = n * leak) (positive : 0 < leak) : n ≤ initial := by
  have h := Nat.mul_le_mul_left n positive
  simp only [Nat.mul_one] at h
  omega

/-- Food stationarity includes ALL named food outflows. Harvest is internal
transfer and cancels from biomass plus stored food. -/
theorem foodBudget (biomass food growth harvest meals births industry spoilage : Int)
    (matched : growth = meals + births + industry + spoilage) :
    (biomass + growth - harvest) +
      (food + harvest - meals - births - industry - spoilage) = biomass + food := by omega

/-- Reserving industrial and care shifts leaves only the residual for harvest. -/
theorem sharedLabor (adults industry care harvest idle : Nat)
    (partition : industry + care + harvest + idle = adults) :
    industry + care + harvest ≤ adults := by omega

/-- Matched scheduled births and deaths keep headcount stationary; this does
not establish maturation or recruitment, which need a cohort transition. -/
theorem replacementBudget (population births deaths : Int)
    (replacement : births = deaths) : population + births - deaths = population := by omega

/-- A uniform finite age vector shifted with one equal newborn cohort is a
fixed point. The discarded terminal cohort and entrant cohort are equal. -/
def cohortStep (births : Nat) (ages : List Nat) : List Nat := births :: ages.dropLast

theorem uniformCohortFixed (births ages : Nat) :
    cohortStep births (List.replicate (ages+1) births) =
      List.replicate (ages+1) births := by
  simp [cohortStep, List.dropLast_replicate, List.replicate_succ]

/-- Stock-dependent production is constrained by BOTH remaining ecological
capacity and the growth fraction. A growth cap alone is not sustainable yield.
For rate numerator/denominator this is the denominator-cleared upper bound. -/
theorem ecologicalGrowthBound (growth biomass capacity cap numerator denominator : Nat)
    (headroom : growth + biomass ≤ capacity)
    (rate : denominator * growth ≤ numerator * biomass)
    (capped : growth ≤ cap) :
    (numerator + denominator) * growth ≤ numerator * capacity ∧ growth ≤ cap := by
  have h := Nat.mul_le_mul_left numerator headroom
  simp only [Nat.mul_add] at h
  constructor
  · simp only [Nat.add_mul]; omega
  · exact capped

theorem ecologicalControlPoint :
    min 120 (min (500 - 400) (400 / 5)) = (80 : Nat) ∧
    (400 + 80 - 80 = 400) ∧ (6 * 80 ≤ 500) := by decide

/-- Concrete whole-worker reference certificate, not the stochastic engine:
20 shifts split 14 harvest/4 care/2 industry; gross food 68 covers effort 14,
24 maintenance meals of 2, birth 4 and fabrication 2. Delivered energy 2
covers recycle/build, each costing 1. -/
theorem wholeWorkerReferenceBudget :
    (14 + 4 + 2 = 20) ∧ (20 + 4 = 24) ∧
    (14 * 4 + 12 = 68) ∧ (14 + 24 * 2 + 4 + 2 = 68) ∧
    (144 + 68 - 68 = 144) ∧ (24 + 68 - (14 + 48 + 4 + 2) = 24) ∧
    (1 + 1 = 2) ∧ (1 + 1 + 4 = 6) := by decide

end CircularResources
