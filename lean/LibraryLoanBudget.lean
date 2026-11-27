import Std

namespace LibraryLoanBudget

/-- Common denominator cleared: rescaling both pools rescales the marginal grant. -/
theorem budget_difference (keep cut weight : Int) :
    keep*weight - cut*weight = (keep-cut)*weight := by
  rw [Int.sub_mul]

theorem reduction_cannot_make_offer_pass
    (keep cut weight hurdle : Int) (h : cut ≤ keep) (w : 0 ≤ weight)
    (hp : hurdle < cut*weight) :
    hurdle < keep*weight :=
  Int.lt_of_lt_of_le hp (Int.mul_le_mul_of_nonneg_right h w)

-- The coefficient, denominator and dollar values are cross-multiplied inputs
-- from the reconciled FY2026 Darien examples, with budgets measured in cents.
def strictPass (budgetCents weight denominator costCents : Int) : Prop :=
  costCents*denominator < budgetCents*weight

instance (budgetCents weight denominator costCents : Int) :
    Decidable (strictPass budgetCents weight denominator costCents) :=
  inferInstanceAs (Decidable (_ < _))

-- Shared fixture weights from the audited one-row reconciliation. A
-- Manchester patron leaves the positive denominator unchanged; a Bethlehem
-- patron increases it by one. No rounded award is used in this test.
def darienWeight (postPositive : Int) : Int :=
  let g : Int := 2631574
  let n : Int := 1074965
  (g-108174)*n*postPositive + (99613*n-99612*postPositive)*g*(g+1)

def darienDenominator (postPositive : Int) : Int :=
  2*2631574*2631575*1074965*postPositive

theorem matched_threshold_witness :
    let man := 1074965
    let beth := 1074966
    strictPass 70363800 (darienWeight man) (darienDenominator man) 35 ∧
    strictPass 56291100 (darienWeight man) (darienDenominator man) 35 ∧
    strictPass 70363800 (darienWeight beth) (darienDenominator beth) 35 ∧
    ¬ strictPass 56291100 (darienWeight beth) (darienDenominator beth) 35 := by
  decide

end LibraryLoanBudget
