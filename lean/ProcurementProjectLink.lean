import Std

namespace ProcurementProjectLink

structure AwardPair where
  left : Nat
  right : Nat
  commonProject : Bool

def publicLedger (p : AwardPair) : List Nat := [p.left, p.right]

def lineEligible (cap : Nat) (p : AwardPair) : Bool :=
  decide (p.left ≤ cap ∧ p.right ≤ cap)

def projectEligible (cap : Nat) (p : AwardPair) : Bool :=
  if p.commonProject then decide (p.left + p.right ≤ cap) else lineEligible cap p

def distinct (a b : Nat) : AwardPair := ⟨a, b, false⟩

def split (a b : Nat) : AwardPair := ⟨a, b, true⟩

theorem samePublicLedger (a b : Nat) : publicLedger (distinct a b) = publicLedger (split a b) :=
  rfl

theorem linksDistinguish (cap a b : Nat) (ha : a ≤ cap) (hb : b ≤ cap) (hs : cap < a + b) :
    lineEligible cap (distinct a b) = true ∧ lineEligible cap (split a b) = true ∧
    projectEligible cap (distinct a b) = true ∧ projectEligible cap (split a b) = false := by
  have hnot : ¬a + b ≤ cap := by omega
  simp [lineEligible, projectEligible, distinct, split, ha, hb, hnot]

theorem publicRuleSame {α : Type} (rule : List Nat → α) (a b : Nat) :
    rule (publicLedger (distinct a b)) = rule (publicLedger (split a b)) :=
  congrArg rule (samePublicLedger a b)

/-- Utilities in units of the square of the common probability denominator.
    Coverage and rates are integer numerators at that common denominator. -/
def utility (den gain coverage rate penalty : Int) : Int :=
  gain * (den * den) - coverage * rate * penalty

theorem utilityGap (den gain coverage t f penalty : Int) :
    utility den gain coverage t penalty - utility den 0 coverage f penalty =
    gain * (den * den) - (coverage * (t - f)) * penalty := by
  simp only [utility, Int.zero_mul, Int.mul_sub, Int.sub_mul]
  omega

theorem weakDeterrence (den gain coverage t f penalty : Int) :
    utility den gain coverage t penalty ≤ utility den 0 coverage f penalty ↔
    gain * (den * den) ≤ coverage * (t - f) * penalty := by
  have h := utilityGap den gain coverage t f penalty
  omega

theorem strictDeterrence (den gain coverage t f penalty : Int) :
    utility den gain coverage t penalty < utility den 0 coverage f penalty ↔
    gain * (den * den) < coverage * (t - f) * penalty := by
  have h := utilityGap den gain coverage t f penalty
  omega

theorem noPublicDeterrence (den gain coverage penalty : Int) (rule : List Nat → Int) (a b : Nat)
    (hgain : 0 < gain * (den * den)) :
    utility den 0 coverage (rule (publicLedger (distinct a b))) penalty <
    utility den gain coverage (rule (publicLedger (split a b))) penalty := by
  rw [← publicRuleSame rule a b]
  simp only [utility, Int.zero_mul]
  omega

end ProcurementProjectLink
