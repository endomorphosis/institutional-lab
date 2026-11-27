import LibraryLoanAwards

namespace LibraryLoanAwardsRegression

open LibraryLoanAwards

example : compatible 5333 := by exact (inferred_count_unique 5333).2 rfl
example : ¬ compatible 0 := by
  intro h
  have := (inferred_count_unique 0).1 h
  omega

example : (2657476 : Int) - (2626241 + 5333) = 25902 := by decide
example : (35181894 : Int) + 35181908 - 2*35181900 = 2 := by decide
example : (158208 : Int) * 239234 > 38379 * 703638 := by decide

end LibraryLoanAwardsRegression
