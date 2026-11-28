import Std

namespace OriginDestinationEndpoints

/-- Shared stayers cancel when comparing two endpoint universes. The inputs
represent counts, not the historical population of all prior residents. -/
theorem reconcile (stay inbound outbound abroad current prior : Int)
    (current_partition : current = stay + inbound + abroad)
    (prior_partition : prior = stay + outbound) :
    prior = current - abroad - inbound + outbound := by
  omega

/-- Gross must dominate either orientation of net if both directions are
nonnegative. This does not compute a survey confidence interval. -/
theorem gross_bounds_net (inbound outbound : Int)
    (hi : 0 ≤ inbound) (ho : 0 ≤ outbound) :
    -(inbound + outbound) ≤ inbound - outbound ∧
    inbound - outbound ≤ inbound + outbound := by
  omega

/-- Equal increments in opposite directions leave the net unchanged while
changing gross accounting by twice the increment. -/
theorem offsetting_flow (inbound outbound extra : Int) :
    (inbound + extra) - (outbound + extra) = inbound - outbound ∧
    (inbound + extra) + (outbound + extra) = inbound + outbound + 2 * extra := by
  omega

end OriginDestinationEndpoints
