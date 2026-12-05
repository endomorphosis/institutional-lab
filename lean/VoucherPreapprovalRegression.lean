import VoucherPreapproval

open VoucherPreapproval

example : fundingGround true true true = true := by decide
example : fundingGround false true true = false := by decide
example : fundingGround true false true = false := by decide
example : fundingGround true true false = false := by decide
example : evidenceAllows none true ∧ evidenceAllows none false := by
  simp [evidenceAllows]
