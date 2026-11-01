import CredibleEnforcement

/-! Two independent enforcers simultaneously choose stand down, lawful support,
or capture support after observing the ruler. This is an integer, two-actor
slice with all actors and both contest options available in the exact runtime
game, NOT a refinement theorem. Own liquid budgets
fund operation costs; outcome values and office are noncash utility. No seizure,
side payments, bargaining, mixed equilibrium, coalition-proofness or ESS claim.
Force victory requires strict superiority over incumbent plus rival coalition;
capture additionally requires the predeclared candidate's personal support.
-/
namespace CoalitionEnforcement

abbrev Action := CredibleEnforcement.Expanded.Action
abbrev Profile := Fin 2 → Action
abbrev Plan := Bool → Profile

structure Game where
  temptation : Int
  officeValue : Nat
  incumbentForce : Nat
  force : Fin 2 → Nat
  budget : Fin 2 → Nat
  cost : Fin 2 → Nat
  candidate : Fin 2
  lawfulValue : Bool → Fin 2 → Int
  captureValue : Bool → Fin 2 → Int

inductive Winner where | incumbent | lawful | capture
  deriving DecidableEq, Repr

def Allowed (g : Game) (i : Fin 2) (a : Action) : Prop :=
  a ≠ .standDown → g.cost i ≤ g.budget i

instance (g : Game) (i : Fin 2) (a : Action) : Decidable (Allowed g i a) :=
  inferInstanceAs (Decidable (a ≠ .standDown → g.cost i ≤ g.budget i))

def Feasible (g : Game) (s : Profile) : Prop := ∀ i, Allowed g i (s i)

def forceFor (g : Game) (s : Profile) (a : Action) : Nat :=
  (if s 0 = a then g.force 0 else 0) + (if s 1 = a then g.force 1 else 0)

def winner (g : Game) (s : Profile) : Winner :=
  if g.incumbentForce + forceFor g s .captureOffice < forceFor g s .executeOrder then .lawful
  else if s g.candidate = .captureOffice ∧
    g.incumbentForce + forceFor g s .executeOrder < forceFor g s .captureOffice
    then .capture else .incumbent

def payoff (g : Game) (h : Bool) (i : Fin 2) (s : Profile) : Int :=
  (match winner g s with
    | .incumbent => 0
    | .lawful => g.lawfulValue h i
    | .capture => g.captureValue h i) -
  (if s i = .standDown then 0 else (g.cost i : Int))

def rulerPayoff (g : Game) (h : Bool) (s : Profile) : Int :=
  (if h then g.temptation else 0) +
  (if winner g s = .incumbent then (g.officeValue : Int) else 0)

def change (s : Profile) (i : Fin 2) (a : Action) : Profile :=
  fun j => if j = i then a else s j

def ContinuationNash (g : Game) (h : Bool) (s : Profile) : Prop :=
  Feasible g s ∧ ∀ i a, Allowed g i a → payoff g h i (change s i a) ≤ payoff g h i s

def StrictContinuationNash (g : Game) (h : Bool) (s : Profile) : Prop :=
  Feasible g s ∧ ∀ i a, Allowed g i a → a ≠ s i →
    payoff g h i (change s i a) < payoff g h i s

def RulerBest (g : Game) (h : Bool) (p : Plan) : Prop :=
  ∀ alternative, rulerPayoff g alternative (p alternative) ≤ rulerPayoff g h (p h)

def SPE (g : Game) (h : Bool) (p : Plan) : Prop :=
  RulerBest g h p ∧ ∀ history, ContinuationNash g history (p history)

/-- All pure continuation selections must restrain the ruler, not just one. -/
def RobustCompliance (g : Game) : Prop := ∀ h p, SPE g h p → h = false

def removalLoss (g : Game) (s : Profile) : Int :=
  if winner g s = .incumbent then 0 else (g.officeValue : Int)

theorem strict_continuation_implies_nash (g : Game) (h : Bool) (s : Profile)
    (strict : StrictContinuationNash g h s) : ContinuationNash g h s := by
  refine ⟨strict.1, ?_⟩
  intro i a feasible
  by_cases same : a = s i
  · have unchanged : change s i a = s := by
      funext j
      simp only [change]
      split
      · rename_i eq; subst j; exact same
      · rfl
    rw [unchanged]
    exact Int.le_refl _
  · exact Int.le_of_lt (strict.2 i a feasible same)

/-- Deterrence depends on the DIFFERENCE between both history outcomes. -/
theorem realized_deviation (g : Game) (p : Plan) :
    rulerPayoff g true (p true) - rulerPayoff g false (p false) =
      g.temptation - (removalLoss g (p true) - removalLoss g (p false)) := by
  simp only [rulerPayoff, removalLoss, Bool.true_eq, Bool.false_eq_true, ↓reduceIte]
  split <;> split <;> omega

theorem compliant_spe_iff (g : Game) (p : Plan) :
    SPE g false p ↔
    ContinuationNash g false (p false) ∧ ContinuationNash g true (p true) ∧
      g.temptation ≤ removalLoss g (p true) - removalLoss g (p false) := by
  have deviation := realized_deviation g p
  constructor
  · intro eqm
    refine ⟨eqm.2 false, eqm.2 true, ?_⟩
    have root := eqm.1 true
    omega
  · intro conditions
    refine ⟨?_, ?_⟩
    · intro alternative
      cases alternative
      · exact Int.le_refl _
      · have bound := conditions.2.2
        omega
    · intro history
      cases history
      · exact conditions.1
      · exact conditions.2.1

theorem backward_induction (g : Game) (h : Bool) (p : Plan)
    (root : RulerBest g h p)
    (compliance : ContinuationNash g false (p false))
    (harm : ContinuationNash g true (p true)) : SPE g h p := by
  refine ⟨root, ?_⟩
  intro b; cases b
  · exact compliance
  · exact harm

def idle : Profile := fun _ => .standDown
def lawful : Profile := fun _ => .executeOrder
def conditionalPlan : Plan := fun h => if h then lawful else idle
def refusalPlan : Plan := fun _ => idle

/-- Every guard alone is too weak. Together they can win, and each values lawful
success after harm. Capture is physically available but negatively valued. -/
def coordination : Game :=
  ⟨1, 2, 1, fun _ => 1, fun _ => 1, fun _ => 1, 1,
    fun h _ => if h then 3 else 0, fun _ _ => -3⟩

theorem coordination_idle_strict (h : Bool) :
    StrictContinuationNash coordination h idle := by
  cases h <;> unfold StrictContinuationNash Feasible
  all_goals simp only [CredibleEnforcement.Expanded.forall_action]
  all_goals decide

theorem coordination_lawful_strict : StrictContinuationNash coordination true lawful := by
  unfold StrictContinuationNash Feasible
  simp only [CredibleEnforcement.Expanded.forall_action]
  decide

theorem coordination_compliant_spe : SPE coordination false conditionalPlan := by
  apply backward_induction
  · unfold RulerBest; decide
  · exact strict_continuation_implies_nash _ _ _ (coordination_idle_strict false)
  · exact strict_continuation_implies_nash _ _ _ coordination_lawful_strict

theorem coordination_harmful_spe : SPE coordination true refusalPlan := by
  apply backward_induction
  · unfold RulerBest; decide
  · exact strict_continuation_implies_nash _ _ _ (coordination_idle_strict false)
  · exact strict_continuation_implies_nash _ _ _ (coordination_idle_strict true)

theorem coordination_root_choices_strict :
    rulerPayoff coordination true lawful < rulerPayoff coordination false idle ∧
    rulerPayoff coordination false idle < rulerPayoff coordination true idle := by decide

/-- This selection failure is NOT indifference: both post-harm equilibria are
strict against every distinct feasible individual action, including capture. -/
theorem strict_equilibria_opposite_ruler_choices :
    StrictContinuationNash coordination true idle ∧
    StrictContinuationNash coordination true lawful ∧
    SPE coordination false conditionalPlan ∧ SPE coordination true refusalPlan :=
  ⟨coordination_idle_strict true, coordination_lawful_strict,
    coordination_compliant_spe, coordination_harmful_spe⟩

theorem favorable_spe_not_robust_compliance :
    SPE coordination false conditionalPlan ∧ ¬ RobustCompliance coordination := by
  refine ⟨coordination_compliant_spe, ?_⟩
  intro robust
  have impossible := robust true refusalPlan coordination_harmful_spe
  cases impossible

/-- Every changed coalition member strictly improves; no transfers or promised
future behavior. This is a diagnostic, not a coalition-proof solution concept. -/
def StrictJointImprovement (g : Game) (h : Bool) (before after : Profile) : Prop :=
  Feasible g after ∧ (∃ i, before i ≠ after i) ∧
    ∀ i, before i ≠ after i → payoff g h i before < payoff g h i after

theorem strict_nash_can_admit_joint_improvement :
    StrictContinuationNash coordination true idle ∧
    StrictJointImprovement coordination true idle lawful := by
  refine ⟨coordination_idle_strict true, ?_⟩
  refine ⟨?_, ⟨0, by decide⟩, ?_⟩
  · unfold Feasible; decide
  · decide

/-- Competing beneficiaries can pay to block each other. The candidate is actor
1; actor 0 prefers lawful success and actor 1 capture. -/
def rivalry : Game :=
  ⟨1, 2, 0, fun _ => 1, fun _ => 1, fun _ => 1, 1,
    fun _ i => if i = 0 then 2 else -3,
    fun _ i => if i = 1 then 2 else -3⟩
def stalemate : Profile := fun i => if i = 0 then .executeOrder else .captureOffice

theorem rival_stalemate_strict (h : Bool) :
    StrictContinuationNash rivalry h stalemate := by
  cases h <;> unfold StrictContinuationNash Feasible
  all_goals simp only [CredibleEnforcement.Expanded.forall_action]
  all_goals decide

theorem rival_stalemate_costly_without_removal :
    winner rivalry stalemate = .incumbent ∧
    payoff rivalry true 0 stalemate = -1 ∧ payoff rivalry true 1 stalemate = -1 := by decide

theorem rival_stalemate_harmful_spe : SPE rivalry true (fun _ => stalemate) := by
  apply backward_induction
  · unfold RulerBest; decide
  · exact strict_continuation_implies_nash _ _ _ (rival_stalemate_strict false)
  · exact strict_continuation_implies_nash _ _ _ (rival_stalemate_strict true)

/-- Paid stalemate is individually strict Nash yet joint stand-down is cheaper
for both. No assumption says they can coordinate this improvement. -/
theorem rival_stalemate_jointly_wasteful :
    StrictJointImprovement rivalry true stalemate idle := by
  refine ⟨?_, ⟨0, by decide⟩, ?_⟩
  · unfold Feasible; decide
  · decide

end CoalitionEnforcement
