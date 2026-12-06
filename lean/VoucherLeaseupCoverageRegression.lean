import VoucherLeaseupCoverage

open VoucherLeaseupCoverage

example : (7 + 2) * (10 + 4) ≤ (8 + 4) * (10 + 2) :=
  all_rows_upper 10 8 7 2 2 4 (by decide) (by decide) (by decide) (by decide)

example : (146347 : Nat) * 197873 < 129162 * 245861 := by decide
example : (5735 : Nat) * 245861 < 141846 * 10000 := by decide
