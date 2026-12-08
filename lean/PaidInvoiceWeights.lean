import Std.Tactic

namespace PaidInvoiceWeights

/-- All four inputs refer to the same paid-invoice reporting cohort.
    The ratio interpretation requires positive paid totals; the
    cross-multiplied identity itself is over integers. -/
theorem difference_expands (timelyCount lateCount timelyValue lateValue : Int) :
    timelyValue * (timelyCount + lateCount) - timelyCount * (timelyValue + lateValue) =
      timelyValue * lateCount - lateValue * timelyCount := by
  rw [Int.mul_add, Int.mul_add, Int.mul_comm timelyCount timelyValue,
      Int.mul_comm timelyCount lateValue]
  omega

/-- With both groups nonempty, the RHS is the cleared-denominator
    comparison of average late and timely reported amounts. -/
theorem value_exceeds_count_iff (timelyCount lateCount timelyValue lateValue : Int) :
    timelyCount * (timelyValue + lateValue) < timelyValue * (timelyCount + lateCount) ↔
      lateValue * timelyCount < timelyValue * lateCount := by
  have h := difference_expands timelyCount lateCount timelyValue lateValue
  omega

/-- Instantiations of the printed aggregates, not evidence that
    the table observes unpaid or bank-settled invoices. -/
theorem sherwood_non_nhs_both_years :
    (17790 : Int) * 324466 < 235856 * 66694 ∧
    (35241 : Int) * 320083 < 253161 * 68055 := by decide

theorem sherwood_nhs_year_direction_differs :
    (632 : Int) * 1759 < 833 * 2250 ∧
    (20494 : Int) * 30258 < 24196 * 28059 := by decide

end PaidInvoiceWeights
