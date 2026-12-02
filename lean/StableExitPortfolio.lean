import Std

/-! Two residents and two unit-quota destinations. F prefers A over B;
R prefers B over A. A ranks R first, B ranks F first. Both destinations
are preferred to staying. Portfolio payoff accounting uses scaled units. -/
namespace StableExitPortfolio

inductive Slot where
  | origin | a | b
  deriving DecidableEq, Repr

open Slot

def feasible (f r : Slot) : Bool :=
  f == origin || r == origin || f != r

def stable (f r : Slot) : Bool :=
  feasible f r &&
  !(f != a && r != a) &&
  !(f == origin) &&
  !(r != b && f != b) &&
  !(r == origin)

def gap (gain originLoss crossF crossR : Int) (f r : Slot) : Int :=
  gain - originLoss + (if f == a then crossF else 0) + (if r == a then crossR else 0)

theorem stable_exactly_two (f r : Slot) :
    stable f r = true ↔ (f = a ∧ r = b) ∨ (f = b ∧ r = a) := by
  cases f <;> cases r <;> decide

theorem strict_sign_reversal (g originLoss crossF crossR : Int)
    (hf : g + crossF < originLoss) (hr : originLoss < g + crossR) :
    gap g originLoss crossF crossR a b < 0 ∧
      0 < gap g originLoss crossF crossR b a := by
  simp [gap]
  omega

theorem routing_invariant_if_equal (g originLoss cross : Int) :
    gap g originLoss cross cross a b = gap g originLoss cross cross b a := by
  simp [gap]

end StableExitPortfolio
