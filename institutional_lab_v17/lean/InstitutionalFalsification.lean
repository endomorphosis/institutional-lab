import Std

/-!
Small exact models, not a proof about actual political institutions.
All utilities are explicit model inputs. No simulator refinement is claimed.
-/
namespace InstitutionalFalsification

namespace Portfolio
inductive Policy where | p | q deriving DecidableEq, Repr
open Policy

def valueA : Policy → Int | p => 10 | q => 12
def valueB : Policy → Int | p => 10 | q => 4
structure Holdings where
  a : Nat
  b : Nat
  deriving Repr

def utility (h : Holdings) (x : Policy) : Int :=
  (h.a : Int) * valueA x + (h.b : Int) * valueB x

def alice : Holdings := ⟨6, 3⟩
def bob : Holdings := ⟨4, 0⟩
def SameRanking (x y : Holdings) : Prop :=
  ∀ a b, utility x a ≤ utility x b ↔ utility y a ≤ utility y b

theorem bothOwnA : alice.a > 0 ∧ bob.a > 0 := by decide
theorem aliceValues : utility alice p = 90 ∧ utility alice q = 84 := by decide
theorem bobValues : utility bob p = 40 ∧ utility bob q = 48 := by decide
theorem oppositePreferences :
    utility alice q < utility alice p ∧ utility bob p < utility bob q := by decide

theorem notSameRanking : ¬ SameRanking alice bob := by
  intro h
  have hb : utility bob p ≤ utility bob q := by decide
  have ha := (h p q).mpr hb
  have hn : ¬ utility alice p ≤ utility alice q := by decide
  exact hn ha

theorem sharedOwnershipInsufficient :
    ¬ (∀ x y : Holdings, x.a > 0 → y.a > 0 → SameRanking x y) := by
  intro h
  exact notSameRanking (h alice bob (by decide) (by decide))

-- The narrower, all-else-equal proposition remains true in this model.
theorem soleAOwnerPrefersQ (a : Nat) (h : 0 < a) :
    utility ⟨a, 0⟩ p < utility ⟨a, 0⟩ q := by
  simp [utility, valueA, valueB]
  omega
end Portfolio

namespace Exit
inductive Charge where | low | high deriving DecidableEq, Repr
inductive Choice where | stay | leave deriving DecidableEq, Repr
open Charge Choice

def rent : Charge → Int | low => 2 | high => 4
def resident (c : Charge) : Choice → Int
  | stay => 6 - rent c
  | leave => 1
def owner (c : Charge) : Choice → Int
  | stay => rent c
  | leave => 0

def Nash (c : Charge) (a : Choice) : Prop :=
  (∀ c', owner c' a ≤ owner c a) ∧
  (∀ a', resident c a' ≤ resident c a)

theorem highStayNash : Nash high stay := by
  constructor
  · intro c; cases c <;> decide
  · intro a; cases a <;> decide

theorem residentWouldPreferLow : resident high stay < resident low stay := by decide
theorem stayingIsRational : resident high leave ≤ resident high stay := by decide

theorem exitAndEquilibriumDoNotMaximizeResidentWelfare :
    Nash high stay ∧ resident high leave ≤ resident high stay ∧
    resident high stay < resident low stay :=
  ⟨highStayNash, stayingIsRational, residentWouldPreferLow⟩

theorem participationBound (income charge outside movingCost : Int) :
    income - charge ≥ outside - movingCost ↔
    charge ≤ income - outside + movingCost := by omega

-- Even zero moving cost does not turn an outside option into a welfare maximum.
theorem zeroMovingCostParticipation : (6 : Int) - 4 ≥ 1 - 0 := by decide
end Exit

namespace Commitment
-- All four inputs use comparable utility/present-value units.
def honor (value : Int) : Int := value
def repudiate (value gain futureLoss sanction : Int) : Int :=
  value + gain - futureLoss - sanction

theorem honorWeaklyOptimal (v g d s : Int) :
    repudiate v g d s ≤ honor v ↔ g ≤ d + s := by
  unfold repudiate honor
  omega

theorem repudiationStrictlyOptimal (v g d s : Int) :
    honor v < repudiate v g d s ↔ d + s < g := by
  unfold repudiate honor
  omega

theorem enforcementThresholdExample :
    repudiate 100 12 5 8 ≤ honor 100 ∧
    honor 100 < repudiate 100 12 5 6 := by decide
end Commitment

namespace Invasion
variable {Strategy : Type}
-- Symmetric one-population game; unilateral deviation against a resident.
def SymmetricNash (payoff : Strategy → Strategy → Int) (resident : Strategy) : Prop :=
  ∀ mutant, payoff mutant resident ≤ payoff resident resident

theorem profitableMutantNotNash (payoff : Strategy → Strategy → Int)
    (resident mutant : Strategy)
    (h : payoff resident resident < payoff mutant resident) :
    ¬ SymmetricNash payoff resident := by
  intro hn
  have hm := hn mutant
  omega

inductive Strategy2 where | resident | mutant deriving DecidableEq, Repr

def examplePayoff : Strategy2 → Strategy2 → Int
  | .resident, .resident => 3
  | .mutant, .resident => 4
  | .resident, .mutant => 1
  | .mutant, .mutant => 2

theorem exampleNotNash : ¬ SymmetricNash examplePayoff .resident :=
  profitableMutantNotNash examplePayoff .resident .mutant (by decide)
end Invasion

end InstitutionalFalsification
