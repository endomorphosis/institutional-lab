import HennepinLevyCalibration

open HennepinLevyCalibration

-- The fixed local loss is one percent. Monetary amounts in the comparison
-- are scaled by 10^7, so the two fractional capacity losses divide exactly.
def supportsAfter (localCap distributionCap targetCents priorTicks bps distPct : Nat) : Prop :=
  let total := targetCents * 1000
  let shared := distributionCap * priorTicks
  fundable (100 * total) (99 * (total - shared + 10 * bps * localCap))
    ((100 - distPct) * shared)

instance (b d t r q y : Nat) : Decidable (supportsAfter b d t r q y) := by
  unfold supportsAfter fundable
  infer_instance

example : ¬ supportsAfter 676965569 87318359 53791273300 66206 50 0 := by decide
example : supportsAfter 676965569 87318359 53791273300 66206 100 0 := by decide
example : ¬ supportsAfter 676965569 87318359 53791273300 66206 100 8 := by decide
example : supportsAfter 185538909 14939670 9399546859 43939 50 0 := by decide
example : ¬ supportsAfter 185538909 14939670 9399546859 43939 50 8 := by decide
example : supportsAfter 185538909 14939670 9399546859 43939 100 8 := by decide
example : ¬ supportsAfter 32993262 11128316 2763337200 60820 50 0 := by decide
example : supportsAfter 32993262 11128316 2763337200 60820 100 0 := by decide
example : ¬ supportsAfter 32993262 11128316 2763337200 60820 100 8 := by decide
example : supportsAfter 192305068 5155942 6342767300 30236 50 8 := by decide
