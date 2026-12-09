import Std

/-! Local arithmetic on an already linked ordinary billing record.
The business-day number and independently classified count of prior-rate
periods are inputs. This does not resolve notice validity, count a calendar,
identify an actual reimbursable amount, or refine a Python implementation. -/
namespace PortInNoticeDelta

def ownerCost (periods newRate : Nat) : Nat := periods * newRate

def excluded (oldRate newRate day priorPeriods : Nat) : Nat :=
  if newRate > oldRate ∧ day > 10 then priorPeriods * (newRate - oldRate) else 0

def authority (periods oldRate newRate day priorPeriods : Nat) : Nat :=
  ownerCost periods newRate - excluded oldRate newRate day priorPeriods

def openBalance (authorized cleared : Nat) : Nat := authorized - cleared
def credit (authorized cleared : Nat) : Nat := cleared - authorized
def nonreimbursable (owner authorized : Nat) : Nat := owner - authorized

theorem authority_le_owner (periods oldRate newRate day priorPeriods : Nat) :
    authority periods oldRate newRate day priorPeriods ≤ ownerCost periods newRate :=
  Nat.sub_le _ _

theorem late_increase_exact {periods oldRate newRate day priorPeriods : Nat}
    (raised : oldRate < newRate) (late : 10 < day) (within : priorPeriods ≤ periods) :
    authority periods oldRate newRate day priorPeriods =
      ownerCost periods newRate - priorPeriods * (newRate - oldRate) ∧
    nonreimbursable (ownerCost periods newRate) (authority periods oldRate newRate day priorPeriods) =
      priorPeriods * (newRate - oldRate) := by
  have covers : priorPeriods * (newRate - oldRate) ≤ ownerCost periods newRate :=
    Nat.mul_le_mul within (Nat.sub_le _ _)
  simp only [authority, excluded, raised, late, and_self, if_true, nonreimbursable]
  exact ⟨True.intro, by omega⟩

theorem not_increased_full (periods oldRate newRate day priorPeriods : Nat)
    (down : newRate ≤ oldRate) :
    authority periods oldRate newRate day priorPeriods = ownerCost periods newRate := by
  have notRaise : ¬ oldRate < newRate := by omega
  simp [authority, excluded, notRaise]

theorem timely_full (periods oldRate newRate day priorPeriods : Nat) (timely : day ≤ 10) :
    authority periods oldRate newRate day priorPeriods = ownerCost periods newRate := by
  have notLate : ¬ 10 < day := by omega
  simp [authority, excluded, notLate]

theorem day_ten_eleven {periods oldRate newRate priorPeriods : Nat}
    (raised : oldRate < newRate) (within : priorPeriods ≤ periods) :
    authority periods oldRate newRate 10 priorPeriods -
      authority periods oldRate newRate 11 priorPeriods = priorPeriods * (newRate - oldRate) := by
  rw [timely_full _ _ _ _ _ (by decide)]
  exact (late_increase_exact raised (by decide) within).2

theorem no_open_and_credit (authorized cleared : Nat) :
    ¬ (0 < openBalance authorized cleared ∧ 0 < credit authorized cleared) := by
  unfold openBalance credit
  omega

/-- Subtracting the credit gives the signed authority minus clearing gap.
    The gap from owner cost also includes the nonreimbursable portion. -/
theorem signed_gap (owner authorized cleared : Nat) (valid : authorized ≤ owner) :
    (openBalance authorized cleared : Int) - (credit authorized cleared : Int) =
      (authorized : Int) - (cleared : Int) ∧
    (owner : Int) - (cleared : Int) =
      (nonreimbursable owner authorized : Int) + (openBalance authorized cleared : Int) -
        (credit authorized cleared : Int) := by
  unfold openBalance credit nonreimbursable
  omega

/-- Fix the linked business day and rates; only vary the classified
    prior-period count. This does not estimate an unlinked count. -/
theorem prefix_antitone (periods oldRate newRate day p q : Nat) (pq : p ≤ q) :
    authority periods oldRate newRate day q ≤ authority periods oldRate newRate day p := by
  unfold authority excluded
  split
  next _ =>
    have delta := Nat.mul_le_mul_right (newRate - oldRate) pq
    omega
  next _ => exact Nat.le_refl _

end PortInNoticeDelta
