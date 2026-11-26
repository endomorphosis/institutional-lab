import RecurringVoucherLiquidity

open RecurringVoucherLiquidity

def immediate : List Int := [-80000, 80000, -95000, 95000, -90000, 90000]
def delayed : List Int := [-80000, -95000, -90000, 80000, 95000, 90000]

example : required immediate = 95000 ∧ required delayed = 265000 := by decide
example : immediate.sum = 0 ∧ delayed.sum = 0 := by decide
example : feasible 100000 immediate ∧ ¬ feasible 100000 delayed := by
  constructor
  · exact (feasible_iff_minimum immediate 100000).2 (by decide)
  · exact (sharp_threshold delayed).2 100000 (by decide)
