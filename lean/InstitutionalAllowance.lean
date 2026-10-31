import Std
/-! Conditional payoff ordering and signed resource-surplus accounting.
Integers are exact common-denominator units, NOT physical food stocks or debt.
No program refinement, empirical constitutional comparison, or ESS is claimed. -/
namespace InstitutionalAllowance

/-- Strictly positive common scaling preserves order, including negative payoffs. -/
theorem positiveScalingOrder (a b k : Int) (positive : 0<k) :
    (k*a≤k*b ↔ a≤b) ∧ (k*a=k*b ↔ a=b) := by
  constructor
  · constructor
    · intro h
      by_cases hab : a≤b
      · exact hab
      · have reverse : b<a := by omega
        have scaled := Int.mul_lt_mul_of_pos_left reverse positive
        omega
    · intro h
      exact Int.mul_le_mul_of_nonneg_left h (by omega)
  · exact Int.mul_eq_mul_left_iff (by omega)

/-- Quarter ownership implies ordering ONLY when actual discounted receipts
AND attributed costs satisfy these proportionality premises in both branches.
Nominal shares alone do not discharge these premises. -/
theorem quarterNetOrdering (ra rb ca cb sa sb da db : Int)
    (receiptA : ra=4*sa) (receiptB : rb=4*sb)
    (costA : ca=4*da) (costB : cb=4*db) :
    ((ra-ca≤rb-cb) ↔ (sa-da≤sb-db)) ∧
    ((ra-ca=rb-cb) ↔ (sa-da=sb-db)) := by omega

def cumulative (flow : Nat → Int) : Nat → Int
  | 0 => 0
  | n+1 => cumulative flow n + flow n

/-- Credit actual net harvest; charge actual physical outflows, discretionary
allocations INCLUDING escrow commitments, and late movement costs. No clipping.
Initial capital, estates and internal transfers are not income in this law. -/
theorem signedAllowanceTelescopes (allowance net physical discretionary late : Nat → Int)
    (initial : allowance 0=0)
    (step : ∀ n, allowance (n+1)=allowance n+net n-physical n-discretionary n-late n) :
    ∀ n, allowance n=cumulative net n-cumulative physical n-
      cumulative discretionary n-cumulative late n := by
  intro n
  induction n with
  | zero => simpa [cumulative] using initial
  | succ n ih => simp only [step,cumulative]; omega

/-- A food transfer changes location, not total physical food. Its discretionary
commitment nevertheless debits the separate eligibility allowance once. -/
theorem transferAndAllowanceDistinct (bank personal escrow allowance paid held : Int) :
    (bank-paid-held)+(personal+paid)+(escrow+held)=bank+personal+escrow ∧
    allowance-paid-held=allowance-(paid+held) := by omega

/-- Releasing already committed escrow is another physical transfer, not a
second discretionary commitment or new resource-surplus income. -/
theorem escrowReleaseNotIncome (personal escrow released : Int) :
    (personal+released)+(escrow-released)=personal+escrow := by omega

/-- Late expenses can create a negative allowance despite earlier settlement
feasibility. Do not truncate this deficit to zero at tick close. -/
theorem lateExpenseDeficit (allowance expense : Int) (exceeds : allowance<expense) :
    allowance-expense<0 := by omega

/-- Next credit must first cover the carried deficit; there is no unconditional
positive balance theorem and no forgiveness by clipping. -/
theorem deficitCarryThreshold (allowance expense credit : Int) :
    0≤allowance-expense+credit ↔ expense-allowance≤credit := by omega

end InstitutionalAllowance
