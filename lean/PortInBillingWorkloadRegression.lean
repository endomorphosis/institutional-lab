import PortInBillingWorkload

open PortInBillingWorkload

example : bounds 310 0 310 = (0, 310) := by decide
example : ¬ canAllocate 310 70 240 69 := by
  rw [sharp_partition 310 70 240 69 (by decide) (by decide)]
  decide
example : reportable true false 2 = false := by decide
example : reportable false true 2 = false := by decide
example : reportable true true 2 = true := by decide
