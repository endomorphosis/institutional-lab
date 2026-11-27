import TerminalClaimThreshold

open TerminalClaimThreshold

-- Cross-scaled by 10^7 at δ=9/10, with a one-unit terminal title loss.
example : requestGain 846100 4782969 < 0 ∧ 0 < requestGain 10000000 4782969 := by
  decide

-- Endpoints are ties, not strict restraint or strict request.
example : requestGain 846100 846100 = 0 ∧ requestGain 10000000 10000000 = 0 := by
  decide
