import ConciliationCashBounds

open ConciliationCashBounds

-- Multiplying the two observed dollar-per-affected levels by 1701 * 8351.
def ffcra : Int := 1982362 * 8351
def flsa : Int := 6422000 * 1701

example : gap ffcra flsa 2 2 > 0 ∧ gap ffcra flsa 1 2 < 0 := by decide
example : gap ffcra flsa 780273000 1182478933 = 0 := by decide
example : gap ffcra flsa 0 2 < 0 ∧ gap ffcra flsa 2 0 > 0 := by decide
