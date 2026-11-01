import Std

/-! A finite, two-stage, complete-information game, not a simulator refinement.
The ruler chooses comply(false)/harm(true); an independent executor observes it
and chooses refuse(false)/attempt(true). Attempts against COMPLIANT rulers remain
available. Own reserves fund operations before collection; no future wage or
legal command forces execution. Force comparison is an explicit deterministic
physical technology, not a theorem about actual conflicts. Utilities, initial
resources, force and history-specific intrinsic/social values are primitives.
Pure SPE here means root optimality and optimality at BOTH singleton continuation
subgames. Neither repeated-game stability, coalition-proofness nor ESS follows.
-/
namespace CredibleEnforcement

structure Game where
  temptation : Int
  officeValue : Nat
  assets : Nat
  seizure : Nat
  reserve : Nat
  cost : Nat
  executorForce : Nat
  incumbentForce : Nat
  successValue : Bool → Int

def collected (g : Game) : Nat := min g.assets g.seizure

def Available (g : Game) (attempt : Bool) : Prop :=
  attempt = true → g.cost ≤ g.reserve
instance (g : Game) (a : Bool) : Decidable (Available g a) := inferInstanceAs
  (Decidable (a = true → g.cost ≤ g.reserve))

def succeeds (g : Game) (attempt : Bool) : Bool :=
  attempt && decide (g.cost ≤ g.reserve ∧ g.incumbentForce < g.executorForce)

def sanction (g : Game) (attempt : Bool) : Int :=
  if succeeds g attempt then (collected g : Int) else 0

def rulerUtility (g : Game) (harm attempt : Bool) : Int :=
  (if harm then g.temptation else 0) +
    (if succeeds g attempt then 0 else (g.officeValue : Int)) - sanction g attempt

def executorUtility (g : Game) (harm attempt : Bool) : Int :=
  sanction g attempt + (if succeeds g attempt then g.successValue harm else 0) -
    (if attempt then (g.cost : Int) else 0)

def PlanAvailable (g : Game) (plan : Bool → Bool) : Prop :=
  ∀ h, Available g (plan h)
def ExecutorBR (g : Game) (h a : Bool) : Prop :=
  Available g a ∧ ∀ alternative, Available g alternative →
    executorUtility g h alternative ≤ executorUtility g h a

def RulerBR (g : Game) (h : Bool) (plan : Bool → Bool) : Prop :=
  ∀ alternative, rulerUtility g alternative (plan alternative) ≤ rulerUtility g h (plan h)

/-- Strategic-form Nash: executor deviations matter only at the reached history.
All available pure complete plans are covered by the reached-action comparison. -/
def Nash (g : Game) (h : Bool) (plan : Bool → Bool) : Prop :=
  PlanAvailable g plan ∧ RulerBR g h plan ∧ ExecutorBR g h (plan h)

def SPE (g : Game) (h : Bool) (plan : Bool → Bool) : Prop :=
  RulerBR g h plan ∧ ∀ history, ExecutorBR g history (plan history)

theorem spe_implies_nash (g : Game) (h : Bool) (plan : Bool → Bool)
    (equilibrium : SPE g h plan) : Nash g h plan := by
  exact ⟨fun history => (equilibrium.2 history).1, equilibrium.1, equilibrium.2 h⟩

/-- Endogenous S is the DIFFERENCE in realized coercion across both histories,
not an externally imposed punishment only on the harmful branch. -/
theorem realized_deviation (g : Game) (plan : Bool → Bool) :
    rulerUtility g true (plan true) - rulerUtility g false (plan false) =
      g.temptation - ((sanction g (plan true) +
        (if succeeds g (plan true) then (g.officeValue : Int) else 0)) -
        (sanction g (plan false) +
        (if succeeds g (plan false) then (g.officeValue : Int) else 0))) := by
  simp only [rulerUtility, Bool.true_eq, ↓reduceIte, Bool.false_eq_true]
  split <;> split <;> omega

theorem no_force_no_sanction (g : Game) (weak : g.executorForce ≤ g.incumbentForce)
    (a : Bool) : sanction g a = 0 := by
  have hn : ¬ g.incumbentForce < g.executorForce := by omega
  simp [sanction, succeeds, hn]

theorem no_funding_no_attempt (g : Game) (short : g.reserve < g.cost)
    (a : Bool) (ha : Available g a) : a = false := by
  cases a
  · rfl
  · have hc := ha rfl; omega

theorem unfunded_spe_harms (g : Game) (short : g.reserve < g.cost)
    (gain : 0 < g.temptation) (h : Bool) (plan : Bool → Bool)
    (eqm : SPE g h plan) : h = true := by
  have hp : ∀ b, plan b = false := fun b =>
    no_funding_no_attempt g short (plan b) (eqm.2 b).1
  cases h
  · have root := eqm.1 true
    simp [hp, rulerUtility, sanction, succeeds] at root
    omega
  · rfl

theorem insufficient_force_spe_harms (g : Game)
    (weak : g.executorForce ≤ g.incumbentForce) (gain : 0 < g.temptation)
    (h : Bool) (plan : Bool → Bool) (eqm : SPE g h plan) : h = true := by
  cases h
  · have root := eqm.1 true
    have hn : ¬ g.incumbentForce < g.executorForce := by omega
    simp [rulerUtility, no_force_no_sanction g weak, succeeds, hn] at root
    omega
  · rfl

theorem refusal_utility (g : Game) (h : Bool) : executorUtility g h false = 0 := by
  simp [executorUtility, sanction, succeeds]

theorem strict_refusal_forces_refusal (g : Game) (h a : Bool)
    (unprofitable : executorUtility g h true < 0) (br : ExecutorBR g h a) : a = false := by
  cases a
  · rfl
  · have better := br.2 false (by simp [Available])
    rw [refusal_utility] at better
    omega

theorem unprofitable_enforcement_spe_harms (g : Game)
    (gain : 0 < g.temptation) (refuse : ∀ h, executorUtility g h true < 0)
    (h : Bool) (plan : Bool → Bool) (eqm : SPE g h plan) : h = true := by
  have hp : ∀ b, plan b = false := fun b =>
    strict_refusal_forces_refusal g b (plan b) (refuse b) (eqm.2 b)
  cases h
  · have root := eqm.1 true
    simp [hp, rulerUtility, sanction, succeeds] at root
    omega
  · rfl

/-- Constructive backward induction: two continuation best responses and the
root comparison suffice. No on-path-only credibility test is substituted. -/
theorem backward_induction (g : Game) (h : Bool) (plan : Bool → Bool)
    (complyBR : ExecutorBR g false (plan false))
    (harmBR : ExecutorBR g true (plan true)) (root : RulerBR g h plan) :
    SPE g h plan := by
  refine ⟨root, ?_⟩
  intro b; cases b
  · exact complyBR
  · exact harmBR

/-- Physical transfers conserve resources except actual operation consumption.
The executor must fund the debit before collecting, rather than borrow against
an automatically enforced future wage. Social/intrinsic utility is not food. -/
theorem resource_ledger (g : Game) (a : Bool) :
    ((g.assets : Int) - sanction g a) +
    ((g.reserve : Int) + sanction g a - (if a then (g.cost : Int) else 0)) =
      (g.assets : Int) + (g.reserve : Int) - (if a then (g.cost : Int) else 0) := by omega

theorem feasible_stocks (g : Game) (a : Bool) (ha : Available g a) :
    0 ≤ (g.assets : Int) - sanction g a ∧
    0 ≤ (g.reserve : Int) + sanction g a - (if a then (g.cost : Int) else 0) := by
  have cap : collected g ≤ g.assets := Nat.min_le_left _ _
  have nonneg : (0 : Int) ≤ (collected g : Int) := by omega
  cases a <;> simp only [Bool.false_eq_true, Bool.true_eq, ↓reduceIte]
  · simp [sanction, succeeds]
  · have funded := ha rfl
    unfold sanction
    split <;> omega

def conditionalPlan : Bool → Bool := id

/-- Necessary AND sufficient conditions for the conditional enforcement plan.
Funding/force do not imply credibility: the executor must want to punish harm
AND not want to seize after compliance. Ties allow other equilibria. -/
theorem conditional_plan_spe_iff (g : Game)
    (funded : g.cost ≤ g.reserve) (strong : g.incumbentForce < g.executorForce) :
    SPE g false conditionalPlan ↔
      (collected g : Int) + g.successValue false - (g.cost : Int) ≤ 0 ∧
      0 ≤ (collected g : Int) + g.successValue true - (g.cost : Int) ∧
      g.temptation ≤ (collected g : Int) + (g.officeValue : Int) := by
  simp [SPE, RulerBR, ExecutorBR, Available, conditionalPlan, rulerUtility,
    executorUtility, sanction, succeeds, funded, strong, Bool.forall_bool]
  omega

/-- When coercion is the same in both histories it supplies no marginal
restraint incentive, even if the absolute seizure/removal loss is large. -/
theorem same_coercion_no_discipline (g : Game) (a : Bool) :
    rulerUtility g true a - rulerUtility g false a = g.temptation := by
  simp [rulerUtility]; omega

def failure : Game := ⟨1, 0, 2, 2, 3, 3, 2, 1, fun _ => 0⟩
def functioning : Game := { failure with successValue := fun h => if h then 2 else 0 }
def abusive : Game := { failure with cost := 1 }

/-- The threat deters at the root and is normal-form Nash, but the executor
would refuse if the harmful history were reached: commitment failure. -/
theorem noncredible_threat_nash_not_spe :
    Nash failure false conditionalPlan ∧ ¬ SPE failure false conditionalPlan := by
  constructor
  · unfold Nash PlanAvailable RulerBR ExecutorBR; decide
  · unfold SPE RulerBR ExecutorBR; decide

/-- The executor's OWN gain makes post-harm punishment credible, while costs
make post-compliance seizure unattractive. No institution label enters payoffs. -/
theorem functioning_spe : SPE functioning false conditionalPlan := by
  unfold SPE RulerBR ExecutorBR; decide

/-- Strictness concerns each distinct feasible action at every decision node. -/
theorem functioning_strict :
    rulerUtility functioning true true < rulerUtility functioning false false ∧
    executorUtility functioning false true < executorUtility functioning false false ∧
    executorUtility functioning true false < executorUtility functioning true true := by decide

theorem functioning_unique_spe (h : Bool) (plan : Bool → Bool)
    (eqm : SPE functioning h plan) : h = false ∧ plan = conditionalPlan := by
  have hfalse := eqm.2 false
  have htrue := eqm.2 true
  have pf : plan false = false := by
    apply strict_refusal_forces_refusal functioning false (plan false) (by decide) hfalse
  have pt : plan true = true := by
    have br := htrue.2 true (by decide)
    cases ht : plan true
    · rw [ht] at br
      have hn : ¬ executorUtility functioning true true ≤ executorUtility functioning true false := by decide
      exact False.elim (hn br)
    · rfl
  have plans : plan = conditionalPlan := by
    funext b; cases b <;> assumption
  constructor
  · have root := eqm.1 false
    rw [plans] at root
    cases h
    · rfl
    · have hn : ¬ rulerUtility functioning false (conditionalPlan false) ≤
          rulerUtility functioning true (conditionalPlan true) := by decide
      exact False.elim (hn root)
  · exact plans

/-- Cheap seizures can make coercion attractive even after compliance. The law
is not encoded as an action prohibition or as physically selective coercion. -/
theorem abuse_after_compliance :
    succeeds abusive true = true ∧
    executorUtility abusive false false < executorUtility abusive false true ∧
    ¬ SPE abusive false conditionalPlan ∧
    SPE abusive true (fun _ => true) := by
  unfold SPE RulerBR ExecutorBR; decide

/-- Without commitment the same failure game instead has a harmful SPE. -/
theorem commitment_failure_harmful_spe : SPE failure true (fun _ => false) := by
  unfold SPE RulerBR ExecutorBR; decide

/-- Weak indifference is not an equilibrium selection rule. Same primitives
can support both a deterrent and a harmful SPE. -/
theorem ties_allow_both_outcomes :
    let g := { failure with cost := 2 }
    SPE g false conditionalPlan ∧ SPE g true (fun _ => false) := by
  dsimp
  unfold SPE RulerBR ExecutorBR; decide

end CredibleEnforcement

/-! Expanded action game: successful removal does NOT force installation of a
lawful nominee. The executor may capture the office instead, using exactly the
same force and budget. The binary results above are only restricted-action
results; this extension states the additional best-response conditions. -/
namespace CredibleEnforcement.Expanded

inductive Action where | standDown | executeOrder | captureOffice
  deriving DecidableEq, Repr

def attempts : Action → Bool | .standDown => false | _ => true

structure ExtendedGame where
  base : Game
  executorOfficeValue : Nat
  captureValue : Bool → Int

def Allowed (g : ExtendedGame) (a : Action) : Prop := Available g.base (attempts a)
def rulerPayoff (g : ExtendedGame) (h : Bool) (a : Action) : Int :=
  rulerUtility g.base h (attempts a)
def executorPayoff (g : ExtendedGame) (h : Bool) (a : Action) : Int :=
  executorUtility g.base h (attempts a) +
    (if a = .captureOffice ∧ succeeds g.base true then
      (g.executorOfficeValue : Int) + g.captureValue h else 0)

def ExecutorBest (g : ExtendedGame) (h : Bool) (a : Action) : Prop :=
  Allowed g a ∧ ∀ alternative, Allowed g alternative →
    executorPayoff g h alternative ≤ executorPayoff g h a

def RulerBest (g : ExtendedGame) (h : Bool) (plan : Bool → Action) : Prop :=
  ∀ alternative, rulerPayoff g alternative (plan alternative) ≤ rulerPayoff g h (plan h)

def Nash (g : ExtendedGame) (h : Bool) (plan : Bool → Action) : Prop :=
  (∀ history, Allowed g (plan history)) ∧ RulerBest g h plan ∧ ExecutorBest g h (plan h)
def SPE (g : ExtendedGame) (h : Bool) (plan : Bool → Action) : Prop :=
  RulerBest g h plan ∧ ∀ history, ExecutorBest g history (plan history)

/-- Explicit strategic form: a unilateral executor deviation replaces its
ENTIRE contingent plan, not merely an on-path recommendation. -/
def StrategicNash (g : ExtendedGame) (h : Bool) (plan : Bool → Action) : Prop :=
  (∀ history, Allowed g (plan history)) ∧ RulerBest g h plan ∧
  ∀ alternativePlan : Bool → Action, (∀ history, Allowed g (alternativePlan history)) →
    executorPayoff g h (alternativePlan h) ≤ executorPayoff g h (plan h)

theorem local_nash_iff_full_plan_nash (g : ExtendedGame) (h : Bool) (plan : Bool → Action) :
    Nash g h plan ↔ StrategicNash g h plan := by
  constructor
  · intro eqm
    exact ⟨eqm.1, eqm.2.1, fun alt feasible => eqm.2.2.2 (alt h) (feasible h)⟩
  · intro eqm
    refine ⟨eqm.1, eqm.2.1, eqm.1 h, ?_⟩
    intro alternative feasible
    exact eqm.2.2 (fun _ => alternative) (fun _ => feasible)

theorem spe_implies_nash (g : ExtendedGame) (h : Bool) (plan : Bool → Action)
    (eqm : SPE g h plan) : Nash g h plan := by
  exact ⟨fun b => (eqm.2 b).1, eqm.1, eqm.2 h⟩

theorem forall_action (p : Action → Prop) :
    (∀ a, p a) ↔ p .standDown ∧ p .executeOrder ∧ p .captureOffice := by
  constructor
  · intro h; exact ⟨h _, h _, h _⟩
  · intro h a; cases a
    · exact h.1
    · exact h.2.1
    · exact h.2.2

def lawfulPlan : Bool → Action | false => .standDown | true => .executeOrder

def enforcementGain (g : ExtendedGame) (h : Bool) : Int :=
  (collected g.base : Int) + g.base.successValue h - (g.base.cost : Int)
def capturePremium (g : ExtendedGame) (h : Bool) : Int :=
  (g.executorOfficeValue : Int) + g.captureValue h

/-- Complete three-action backward-induction characterization. The last
condition is the missing post-victory obedience constraint, NOT a rule assumed
to be obeyed. The second condition rules out capture after compliance. -/
theorem lawful_plan_spe_iff (g : ExtendedGame)
    (funded : g.base.cost ≤ g.base.reserve)
    (strong : g.base.incumbentForce < g.base.executorForce) :
    SPE g false lawfulPlan ↔
      enforcementGain g false ≤ 0 ∧
      enforcementGain g false + capturePremium g false ≤ 0 ∧
      0 ≤ enforcementGain g true ∧
      capturePremium g true ≤ 0 ∧
      g.base.temptation ≤ (collected g.base : Int) + (g.base.officeValue : Int) := by
  simp [SPE, RulerBest, ExecutorBest, forall_action, Bool.forall_bool,
    Allowed, Available, lawfulPlan, rulerPayoff, executorPayoff, attempts,
    rulerUtility, executorUtility, sanction, succeeds, funded, strong,
    enforcementGain, capturePremium]
  omega

/-- A capture opportunity can invalidate a restricted binary equilibrium. -/
theorem profitable_capture_refutes_lawful_spe (g : ExtendedGame)
    (funded : g.base.cost ≤ g.base.reserve)
    (strong : g.base.incumbentForce < g.base.executorForce)
    (capture : 0 < capturePremium g true) : ¬ SPE g false lawfulPlan := by
  intro eqm
  have constraint := (lawful_plan_spe_iff g funded strong).mp eqm
  omega

/-- Capture and execution have identical coercive feasibility and ruler losses;
no installed-law exception changes physical possibilities. -/
theorem capture_same_physical_capability (g : ExtendedGame) (h : Bool) :
    (Allowed g .captureOffice ↔ Allowed g .executeOrder) ∧
    rulerPayoff g h .captureOffice = rulerPayoff g h .executeOrder := by
  exact ⟨Iff.rfl, rfl⟩

def captureTemptation : ExtendedGame := ⟨functioning, 2, fun _ => 0⟩
def lawfulPreferences : ExtendedGame := ⟨functioning, 2, fun _ => -3⟩

/-- The former binary favorable instance fails once profitable capture is
available. This is not repaired by naming an action 'executeOrder'. -/
theorem binary_success_not_extended_success :
    CredibleEnforcement.SPE functioning false conditionalPlan ∧
    ¬ SPE captureTemptation false lawfulPlan := by
  refine ⟨functioning_spe, ?_⟩
  exact profitable_capture_refutes_lawful_spe captureTemptation (by decide) (by decide) (by decide)

/-- Functioning legal execution requires explicit preferences that outweigh
private office capture, in addition to punishment and no-abuse incentives. -/
theorem extended_functioning_spe : SPE lawfulPreferences false lawfulPlan := by
  apply (lawful_plan_spe_iff lawfulPreferences (by decide) (by decide)).mpr
  decide

/-- Those preferences give strict comparisons against BOTH alternatives at
both continuation histories, plus strict ruler restraint. -/
theorem extended_functioning_strict :
    executorPayoff lawfulPreferences false .executeOrder < executorPayoff lawfulPreferences false .standDown ∧
    executorPayoff lawfulPreferences false .captureOffice < executorPayoff lawfulPreferences false .standDown ∧
    executorPayoff lawfulPreferences true .standDown < executorPayoff lawfulPreferences true .executeOrder ∧
    executorPayoff lawfulPreferences true .captureOffice < executorPayoff lawfulPreferences true .executeOrder ∧
    rulerPayoff lawfulPreferences true .executeOrder < rulerPayoff lawfulPreferences false .standDown := by decide

end CredibleEnforcement.Expanded
