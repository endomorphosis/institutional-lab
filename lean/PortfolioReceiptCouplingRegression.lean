import PortfolioReceiptCoupling
open PortfolioReceiptCoupling
-- Total mass 4; one unit of q is one quarter of total probability.
example : margin8AgainstR 2 0 = -12 ∧ margin8AgainstR 2 1 = 0 ∧
    margin8AgainstR 2 2 = 12 := by decide
