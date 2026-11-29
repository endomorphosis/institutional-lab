import Std

namespace QueueTiming

/-- A two-phase first-event cohort consists of the current crossing and any
next-queue crossings, plus deaths before that queue and survivors who stay. -/
theorem first_event_partition
    (exposed current deaths secondRisk secondOn secondOff nextOn nextOff stayOn stayOff : Nat)
    (h₁ : exposed = current + deaths + secondRisk)
    (h₂ : secondRisk = secondOn + secondOff)
    (h₃ : secondOn = nextOn + stayOn)
    (h₄ : secondOff = nextOff + stayOff) :
    exposed = current + (nextOn + nextOff) + deaths + (stayOn + stayOff) := by omega

/-- Using the initial number exposed cannot undercount the second-queue
denominator, but it generally gives a different rate. -/
theorem remaining_risk
    (exposed current deaths secondRisk nextCross : Nat)
    (h₁ : exposed = current + deaths + secondRisk) (h₂ : nextCross ≤ secondRisk) :
    current + nextCross ≤ exposed ∧ nextCross ≤ secondRisk ∧ secondRisk ≤ exposed := by omega

end QueueTiming
