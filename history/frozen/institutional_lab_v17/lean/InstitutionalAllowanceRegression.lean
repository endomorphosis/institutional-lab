import InstitutionalAllowance
open InstitutionalAllowance
example : ((-8 : Int)≤4 ↔ -2≤1) ∧ ((-8 : Int)=4 ↔ -2=1) := by decide
example : (1-3 : Int)<0 := lateExpenseDeficit 1 3 (by decide)
example : ¬ (0 : Int)≤1-3+1 := by decide
example : (0 : Int)≤1-3+2 := by decide
-- Nominal quarter claims do not imply proportional costs or tied ordering.
example : (8-3 : Int) > 4-0 ∧ (2-3 : Int) < 1-0 := by decide
