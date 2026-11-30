import CappedFiscalClearing
open CappedFiscalClearing

example : (3 : Int) ≤ 4 → (90 : Int) + 3 < 95 :=
  fun h => smaller_opening_fails 90 4 3 95 h (by decide)

example : (14 : Int) ≤ 10 + 4 → (14 : Int) - 10 ≤ 4 :=
  fun h => all_paid_needs_opening 10 4 14 h
