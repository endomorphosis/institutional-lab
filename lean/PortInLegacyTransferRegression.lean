import PortInLegacyTransfer

open PortInLegacyTransfer

example : usable 2000 10 10 = 2000 := by decide
example : gap 10000 0 8000 (usable 2000 11 10) = 2000 := by decide
example : gap 10000 0 8000 1000 = 1000 := by decide
example : 0 < gap 10000 0 8000 1000 := by
  exact uncloseable_if_claim_too_small 10000 0 8000 1500 1000 (by decide)
    (by unfold requiredLegacy; decide)
