import RecurringVoucherPayer

open RecurringVoucherPayer

example : hap [(80000, true), (95000, true), (90000, false)] = 265000 := by decide
example : reimbursement [(80000, true), (95000, true), (90000, false)] = 175000 := by decide
example : absorbed [(80000, true), (95000, true), (90000, false)] = 90000 := by decide
example : 1821 + 9053 = (10874 : Nat) ∧ 1817992 + 4226055 = (6044047 : Nat) := by decide
example : 213 * 4226055 * 1821 < (100 * 1817992 * 9053 : Nat) ∧
    100 * 1817992 * 9053 < (214 * 4226055 * 1821 : Nat) := by decide
