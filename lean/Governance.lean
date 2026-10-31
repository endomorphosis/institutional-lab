import Std

/-!
Explicit finite governance examples and an abstract authorization model.
These statements do not verify the Python implementation, institutional welfare,
or any claim that a voting mechanism faithfully captures an entire regime.
-/
namespace Governance

inductive Policy where | p | q deriving DecidableEq, Repr
inductive Voter where | alice | bob | carol deriving DecidableEq, Repr
open Policy Voter

def preference : Voter → Policy | alice => p | bob => q | carol => q
def shares : Voter → Nat | alice => 6 | bob => 4 | carol => 0
def residentWeight (_ : Voter) : Nat := 1

def score (weight : Voter → Nat) (proposal : Policy) : Nat :=
  (if preference alice = proposal then weight alice else 0) +
  (if preference bob = proposal then weight bob else 0) +
  (if preference carol = proposal then weight carol else 0)

-- Explicit, shared tie rule: q is the default, not a welfare preference.
def select (weight : Voter → Nat) : Policy :=
  if score weight p > score weight q then p else q

theorem exactlyTwoPositiveOwners :
    shares alice > 0 ∧ shares bob > 0 ∧ shares carol = 0 := by decide

theorem weightedScores : score shares p = 6 ∧ score shares q = 4 := by decide

theorem residentScores :
    score residentWeight p = 1 ∧ score residentWeight q = 2 := by decide

theorem shareholderSelectsP : select shares = p := by decide

theorem residentsSelectQ : select residentWeight = q := by decide

theorem distinctRulesCanDisagree : select shares ≠ select residentWeight := by decide

-- Neither result relies on a tie, and neither states which policy is better.
theorem exampleHasNoTies :
    score shares p ≠ score shares q ∧
    score residentWeight p ≠ score residentWeight q := by decide

structure State where
  controller : Nat
  ore : Nat
  material : Nat
  embodied : Nat
  waste : Nat
  deriving DecidableEq, Repr

def Authorized (s : State) (actor : Nat) : Prop := actor = s.controller

def replaceController (s : State) (successor : Nat) : State :=
  { s with controller := successor }

def stockLedger (s : State) : Nat × Nat × Nat × Nat :=
  (s.ore, s.material, s.embodied, s.waste)

def mineralTotal (s : State) : Nat := s.ore + s.material + s.embodied + s.waste

theorem successorAuthorized (s : State) (successor : Nat) :
    Authorized (replaceController s successor) successor := by rfl

theorem replacedControllerNotAuthorized (s : State) (successor : Nat)
    (changed : s.controller ≠ successor) :
    ¬ Authorized (replaceController s successor) s.controller := by
  exact changed

theorem authorizationIsExclusive (s : State) (a b : Nat)
    (ha : Authorized s a) (hb : Authorized s b) : a = b := by
  exact ha.trans hb.symm

theorem replacementPreservesStockLedger (s : State) (successor : Nat) :
    stockLedger (replaceController s successor) = stockLedger s := by rfl

theorem replacementPreservesMineralTotal (s : State) (successor : Nat) :
    mineralTotal (replaceController s successor) = mineralTotal s := by rfl

-- Consent is an explicit predicate, not a characterization of all anarchic rules.
def Unanimous (accepts : Voter → Policy → Prop) (proposal : Policy) : Prop :=
  ∀ voter, accepts voter proposal

theorem dissentPrecludesUnanimity (accepts : Voter → Policy → Prop)
    (proposal : Policy) (dissenter : Voter) (h : ¬ accepts dissenter proposal) :
    ¬ Unanimous accepts proposal := by
  intro unanimous
  exact h (unanimous dissenter)

def acceptsPreferred (v : Voter) (proposal : Policy) : Prop := preference v = proposal

theorem disputedPNotUnanimous : ¬ Unanimous acceptsPreferred p := by
  exact dissentPrecludesUnanimity acceptsPreferred p bob (by simp [acceptsPreferred, preference])

theorem disputedQNotUnanimous : ¬ Unanimous acceptsPreferred q := by
  exact dissentPrecludesUnanimity acceptsPreferred q alice (by simp [acceptsPreferred, preference])

-- Regression checks: changing weights changes the vote, while a repeated
-- controller assignment does not revoke that same controller's identity.
example : select (fun v => if v = alice then 1 else 4) = q := by decide
example : score (fun _ => 0) p = score (fun _ => 0) q := by decide
example : select (fun _ => 0) = q := by decide
example (s : State) : Authorized (replaceController s s.controller) s.controller := by rfl
example (s : State) (n : Nat) : (replaceController s n).ore = s.ore := by rfl
example : Unanimous (fun _ _ => True) p := by intro _; trivial

end Governance
